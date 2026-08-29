"""
PrimerScope - SQLAlchemy Models for MVP
"""
import uuid
import json
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    analyses = relationship("AnalysisJob", back_populates="project", cascade="all, delete-orphan")


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id = Column(String, primary_key=True, default=generate_uuid)
    project_id = Column(String, ForeignKey("projects.id"), nullable=True)
    name = Column(String(255), nullable=False, default="Analysis Job")
    status = Column(String(50), default="completed")  # completed, failed
    
    forward_primer = Column(String(500), nullable=False)
    reverse_primer = Column(String(500), nullable=False)
    probe = Column(String(500), nullable=True)
    
    target_input_summary = Column(Text, nullable=True)
    algorithm_version = Column(String(50), default="1.0.0-mvp")
    parameters_json = Column(Text, nullable=True)
    result_json = Column(Text, nullable=False)  # Full JSON payload for exact reproducibility
    
    overall_classification = Column(String(100), nullable=True)
    total_sequences = Column(Integer, default=0)
    candidates_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    project = relationship("Project", back_populates="analyses")

    def set_parameters(self, data: dict):
        self.parameters_json = json.dumps(data, ensure_ascii=False)

    def get_parameters(self) -> dict:
        return json.loads(self.parameters_json) if self.parameters_json else {}

    def set_result(self, data: dict):
        self.result_json = json.dumps(data, ensure_ascii=False)

    def get_result(self) -> dict:
        return json.loads(self.result_json) if self.result_json else {}
