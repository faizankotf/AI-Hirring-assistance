import os
from contextlib import contextmanager
from sqlalchemy.orm import Session
from models.models import Candidate
from src.db import SessionLocal
from src.extractor import extract_text
from src.preprocess import preprocess
from src.features import extract_skills, extract_experience
from src.embeddings import encode
from src.faiss_store import build_index, search_index
from src.utils.hash_utils import get_file_hash


# -------------------------
# DB SESSION
# -------------------------
@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------------
# DECISION ENGINE
# -------------------------
def get_decision(score: float):
    score = float(score)

    if score >= 0.75:
        return "Shortlisted"
    elif score >= 0.50:
        return "Consider"
    else:
        return "Rejected"


# -------------------------
# REBUILD FAISS (IMPORTANT)
# -------------------------
def rebuild_faiss():
    db = SessionLocal()

    candidates = db.query(Candidate).all()

    texts = []
    for c in candidates:
        if c.skills:
            texts.append(c.skills)

    if texts:
        vectors = encode(texts)
        build_index(vectors)

    db.close()


# -------------------------
# PROCESS RESUMES
# -------------------------
def process_resumes(paths=None, hashes=None):

    db = SessionLocal()
    new_added = False

    for path, file_hash in zip(paths, hashes):

        # duplicate check
        existing = db.query(Candidate).filter(
            Candidate.hash == file_hash
        ).first()

        if existing:
            print(f"Skipping duplicate: {path}")
            continue

        try:
            # RAW text (important)
            raw_text = extract_text(path)

            # experience from raw
            exp = extract_experience(raw_text)

            # clean text for skills
            clean = preprocess(raw_text)
            skills = extract_skills(clean)

            name = os.path.splitext(os.path.basename(path))[0]

            db.add(Candidate(
                name=name,
                resume_path=path.replace("\\", "/"),
                resume_filename=os.path.basename(path),
                skills=",".join(skills),
                experience=float(exp or 0.0),
                score=0.0,
                hash=file_hash
            ))

            new_added = True

        except Exception as e:
            print(f"Error processing {path}: {e}")

    db.commit()
    db.close()

    # ✅ rebuild FAISS only when new data added
    if new_added:
        rebuild_faiss()

    return {"msg": "processed"}


# -------------------------
# RANK CANDIDATES
# -------------------------
def rank_candidates(job_desc: str, top_k: int = 5):

    with get_db() as db:

        candidates = db.query(Candidate).all()

        if not candidates:
            return []

        job_vec = encode([job_desc])[0]

        distances, indices = search_index(job_vec, top_k=len(candidates))

        results = []

        for rank, idx in enumerate(indices):

            # SAFE mapping (same order because we rebuild)
            if idx >= len(candidates):
                continue

            c = candidates[idx]

            # similarity
            distance = distances[rank]
            similarity = 1 / (1 + float(distance))

            # skill score
            skill_score = len(c.skills.split(",")) / 10 if c.skills else 0

            # experience score
            exp_score = min(float(c.experience or 0.0) / 10.0, 1.0)

            # final score
            score = (
                0.7 * similarity +
                0.2 * skill_score +
                0.1 * exp_score
            )

            score = round(max(0.0, min(score, 1.0)), 4)

            decision = get_decision(score)

            c.score = score

            results.append({
                "name": c.name,
                "score": score,
                "decision": decision,
                "resume_link": f"/download/{c.resume_filename}",
                "uploaded_at": str(c.created_at)
            })

        db.commit()

    return sorted(results, key=lambda x: x["score"], reverse=True)[:top_k]