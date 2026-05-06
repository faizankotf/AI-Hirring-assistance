from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from datetime import datetime
from src.db import Base
from sqlalchemy.sql import func


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True)
    name = Column(String, index=True)  # NER extracted name
    resume_path = Column(String)
    resume_filename = Column(String)
    skills = Column(Text)
    experience = Column(Float, default=0.0)
    score = Column(Float, default=0.0)
    hash = Column(String, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    title = Column(String, index=True)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())