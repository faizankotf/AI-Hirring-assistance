import os
import shutil
from contextlib import contextmanager
from src.db import SessionLocal
from models.models import Candidate, Job
import src.faiss_store as faiss_store   

RESUME_DIR = "data/resumes"
FAISS_PATH = "data/faiss.index"


@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def clean_database():
    with get_db() as db:
        db.query(Candidate).delete()
        db.query(Job).delete()
        db.commit()

    print("✅ Database cleaned")


def clean_resume_folder():
    if os.path.exists(RESUME_DIR):
        shutil.rmtree(RESUME_DIR)

    os.makedirs(RESUME_DIR, exist_ok=True)

    print("✅ Resume folder cleaned")


def reset_faiss():
    faiss_store.index = None   

    if os.path.exists(FAISS_PATH):
        os.remove(FAISS_PATH)

    print("✅ FAISS index reset")


def reset_system():
    clean_database()
    clean_resume_folder()
    reset_faiss()

    return {"msg": "System fully reset (DB + Files + Embeddings)"}


