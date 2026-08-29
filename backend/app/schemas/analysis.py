"""
PrimerScope - Pydantic Schemas for Validation and API
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ValidateRequest(BaseModel):
    forward_primer: str = Field(..., description="Forward primer sequence (5'->3')", min_length=5)
    reverse_primer: str = Field(..., description="Reverse primer sequence (5'->3')", min_length=5)
    probe: Optional[str] = Field(None, description="Optional probe sequence (5'->3')")
    target_input: str = Field(..., description="Target FASTA text or plain DNA sequence")
    
    # Advanced settings
    min_amplicon_size: int = Field(50, ge=20, le=10000)
    max_amplicon_size: int = Field(3000, ge=50, le=50000)
    max_mismatches: int = Field(3, ge=0, le=10)
    max_3prime_mismatches: int = Field(1, ge=0, le=5)
    na_conc_mM: float = Field(50.0, ge=1.0, le=1000.0)
    primer_conc_nM: float = Field(200.0, ge=1.0, le=10000.0)


class SaveAnalysisRequest(ValidateRequest):
    name: Optional[str] = Field("My Primer Validation", max_length=255)


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)


class ProjectSummary(BaseModel):
    id: str
    name: str
    description: Optional[str]
    created_at: str
    analysis_count: int = 0


class AnalysisSummaryItem(BaseModel):
    id: str
    project_id: Optional[str]
    name: str
    forward_primer: str
    reverse_primer: str
    overall_classification: Optional[str]
    total_sequences: int
    candidates_count: int
    algorithm_version: str
    created_at: str
