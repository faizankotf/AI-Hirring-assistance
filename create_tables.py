from src.db import engine, Base
from src.models import Candidate, Job

print("Creating tables...")

Base.metadata.create_all(bind=engine)

print("Done ✅")