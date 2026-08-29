"""
PrimerScope - Projects API Endpoints
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.project import Project, AnalysisJob
from app.schemas.analysis import ProjectCreate, ProjectSummary

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=List[ProjectSummary])
def list_projects(db: Session = Depends(get_db)):
    """プロジェクト一覧を取得"""
    projects = db.query(Project).order_by(Project.created_at.desc()).all()
    results = []
    for p in projects:
        count = db.query(AnalysisJob).filter(AnalysisJob.project_id == p.id).count()
        results.append(ProjectSummary(
            id=p.id,
            name=p.name,
            description=p.description,
            created_at=p.created_at.isoformat() if p.created_at else "",
            analysis_count=count
        ))
    return results


@router.post("", response_model=ProjectSummary)
def create_project(req: ProjectCreate, db: Session = Depends(get_db)):
    """新規プロジェクトを作成"""
    proj = Project(name=req.name, description=req.description)
    db.add(proj)
    db.commit()
    db.refresh(proj)
    return ProjectSummary(
        id=proj.id,
        name=proj.name,
        description=proj.description,
        created_at=proj.created_at.isoformat() if proj.created_at else "",
        analysis_count=0
    )


@router.get("/{project_id}")
def get_project_detail(project_id: str, db: Session = Depends(get_db)):
    """プロジェクト詳細および配下の解析一覧を取得"""
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="プロジェクトが見つかりません。")

    analyses = db.query(AnalysisJob).filter(AnalysisJob.project_id == project_id).order_by(AnalysisJob.created_at.desc()).all()
    
    return {
        "id": proj.id,
        "name": proj.name,
        "description": proj.description,
        "created_at": proj.created_at.isoformat() if proj.created_at else "",
        "analyses": [
            {
                "id": a.id,
                "name": a.name,
                "forward_primer": a.forward_primer,
                "reverse_primer": a.reverse_primer,
                "overall_classification": a.overall_classification,
                "total_sequences": a.total_sequences,
                "candidates_count": a.candidates_count,
                "created_at": a.created_at.isoformat() if a.created_at else ""
            }
            for a in analyses
        ]
    }


@router.delete("/{project_id}")
def delete_project(project_id: str, db: Session = Depends(get_db)):
    """プロジェクト削除"""
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="プロジェクトが見つかりません。")
    db.delete(proj)
    db.commit()
    return {"success": True, "message": f"プロジェクト '{proj.name}' を削除しました。"}
