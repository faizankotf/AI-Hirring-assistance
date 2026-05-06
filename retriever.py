from langchain_core.documents import Document
from src.db import SessionLocal
from models.models import Candidate
def get_docs():
    db = SessionLocal()
    cands = db.query(Candidate).order_by(Candidate.score.desc()).limit(5).all()

    docs = []
    for c in cands:
        docs.append(Document(page_content=f"""
        Candidate: {c.name}
        Skills: {c.skills}
        Experience: {c.experience}
        Score: {c.score}
        """))

    db.close()
    return docs

