from fastapi import FastAPI, UploadFile, File, HTTPException
import os
import uuid
import hashlib
from pydantic import BaseModel

from src.db import Base, engine, SessionLocal
from models.models import Job, Candidate
from src.pipeline import process_resumes, rank_candidates
from src.rag.qa_chain import get_chain
from src.rag.retriever import get_docs
from src.reset_system import reset_system, clean_database, clean_resume_folder, reset_faiss


app = FastAPI()
Base.metadata.create_all(bind=engine)

RESUME_DIR = "data/resumes"
os.makedirs(RESUME_DIR, exist_ok=True)

qa_chain = get_chain()


# -------------------------
# UPLOAD API
# -------------------------
@app.post("/upload/")
async def upload(file: UploadFile = File(...)):

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    try:
        file_bytes = await file.read()
        file_hash = hashlib.md5(file_bytes).hexdigest()

        db = SessionLocal()
        try:
            existing = db.query(Candidate).filter(
                Candidate.hash == file_hash
            ).first()

            if existing:
                raise HTTPException(
                    status_code=400,
                    detail="Duplicate resume already uploaded"
                )
        finally:
            db.close()

        unique_name = f"{uuid.uuid4()}.pdf"
        path = os.path.join(RESUME_DIR, unique_name)

        with open(path, "wb") as buffer:
            buffer.write(file_bytes)

        # ✅ correct processing
        process_resumes(paths=[path], hashes=[file_hash])

        return {
            "msg": "uploaded & processed",
            "filename": unique_name,
            "path": path.replace("\\", "/")
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------
# ADD JOB
# -------------------------
@app.post("/add_job/")
def add_job(title: str, description: str):
    db = SessionLocal()
    try:
        db.add(Job(title=title, description=description))
        db.commit()
    finally:
        db.close()

    return {"msg": "job added"}


# -------------------------
# RANK
# -------------------------
@app.get("/rank/{job_id}")
def rank(job_id: int):

    db = SessionLocal()

    try:
        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        result = rank_candidates(job.description)

        return {"ranking": result}

    finally:
        db.close()


# -------------------------
# RAG QA
# -------------------------
class AskRequest(BaseModel):
    question: str


@app.post("/ask/")
def ask(req: AskRequest):

    docs = get_docs()
    context = "\n".join([d.page_content for d in docs[:5]])

    answer = qa_chain.invoke({
        "context": context,
        "question": req.question
    })

    return {"answer": answer}


# -------------------------
# RESET
# -------------------------
class ResetRequest(BaseModel):
    type: str


@app.post("/reset/")
def reset(req: ResetRequest):
    try:
        if req.type == "db":
            clean_database()
        elif req.type == "files":
            clean_resume_folder()
        elif req.type == "faiss":
            reset_faiss()
        elif req.type == "all":
            return reset_system()
        else:
            return {"error": "Invalid type"}

        return {"msg": f"{req.type} reset done"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))