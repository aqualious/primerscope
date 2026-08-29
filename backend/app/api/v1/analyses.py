"""
PrimerScope - Analysis API Endpoints
"""
import io
import csv
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.project import Project, AnalysisJob
from app.schemas.analysis import ValidateRequest, SaveAnalysisRequest, AnalysisSummaryItem
from app.engine.validator_service import validate_primers_against_sequences, ALGORITHM_VERSION

router = APIRouter(prefix="/analyses", tags=["analyses"])


@router.post("/quick-validate")
def quick_validate(req: ValidateRequest):
    """
    即時解析エンドポイント（プロジェクトへの保存を伴わずに検証結果を即座に返す）
    """
    res = validate_primers_against_sequences(
        forward_primer=req.forward_primer,
        reverse_primer=req.reverse_primer,
        target_input=req.target_input,
        probe=req.probe,
        min_amplicon_size=req.min_amplicon_size,
        max_amplicon_size=req.max_amplicon_size,
        max_mismatches=req.max_mismatches,
        max_3prime_mismatches=req.max_3prime_mismatches,
        na_conc_mM=req.na_conc_mM,
        primer_conc_nM=req.primer_conc_nM
    )
    return res


@router.post("/save-and-validate")
def save_and_validate(
    req: SaveAnalysisRequest,
    project_id: str = None,
    db: Session = Depends(get_db)
):
    """
    解析を実行し、プロジェクト（またはグローバル履歴）に結果を永続化する。
    """
    if project_id:
        proj = db.query(Project).filter(Project.id == project_id).first()
        if not proj:
            raise HTTPException(status_code=404, detail="プロジェクトが見つかりません。")

    res = validate_primers_against_sequences(
        forward_primer=req.forward_primer,
        reverse_primer=req.reverse_primer,
        target_input=req.target_input,
        probe=req.probe,
        min_amplicon_size=req.min_amplicon_size,
        max_amplicon_size=req.max_amplicon_size,
        max_mismatches=req.max_mismatches,
        max_3prime_mismatches=req.max_3prime_mismatches,
        na_conc_mM=req.na_conc_mM,
        primer_conc_nM=req.primer_conc_nM
    )

    if not res.get("success"):
        return res

    summary = res["summary"]
    job = AnalysisJob(
        project_id=project_id,
        name=req.name or "Primer Validation Job",
        status="completed",
        forward_primer=req.forward_primer,
        reverse_primer=req.reverse_primer,
        probe=req.probe,
        target_input_summary=f"{summary['total_sequences']} sequences analyzed",
        algorithm_version=ALGORITHM_VERSION,
        overall_classification=summary["overall_classification"],
        total_sequences=summary["total_sequences"],
        candidates_count=summary["candidates_count"]
    )
    job.set_parameters(req.model_dump())
    job.set_result(res)

    db.add(job)
    db.commit()
    db.refresh(job)

    res["job_id"] = job.id
    return res


@router.get("/recent")
def get_recent_analyses(db: Session = Depends(get_db)):
    """最近の解析履歴一覧を取得"""
    jobs = db.query(AnalysisJob).order_by(AnalysisJob.created_at.desc()).limit(20).all()
    return [
        {
            "id": j.id,
            "project_id": j.project_id,
            "name": j.name,
            "forward_primer": j.forward_primer,
            "reverse_primer": j.reverse_primer,
            "overall_classification": j.overall_classification,
            "total_sequences": j.total_sequences,
            "candidates_count": j.candidates_count,
            "algorithm_version": j.algorithm_version,
            "created_at": j.created_at.isoformat() if j.created_at else ""
        }
        for j in jobs
    ]


@router.get("/{job_id}")
def get_analysis_by_id(job_id: str, db: Session = Depends(get_db)):
    """保存された解析結果を完全復元（再現性担保）"""
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="指定された解析ジョブが見つかりません。")

    res = job.get_result()
    res["job_id"] = job.id
    res["job_name"] = job.name
    res["project_id"] = job.project_id
    res["saved_at"] = job.created_at.isoformat() if job.created_at else ""
    return res


@router.get("/{job_id}/export/csv")
def export_analysis_csv(job_id: str, db: Session = Depends(get_db)):
    """解析結果のCSVダウンロード"""
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="解析結果が見つかりません。")

    res = job.get_result()
    seq_results = res.get("sequence_results", [])

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Sequence ID", "Description", "Length (bp)", "Classification",
        "Amplicon Length (bp)", "Amplicon Start", "Amplicon End",
        "Forward Mismatches", "Forward 3' Mismatches (5bp)",
        "Reverse Mismatches", "Reverse 3' Mismatches (5bp)",
        "Reasons"
    ])

    for item in seq_results:
        amp = item.get("primary_amplicon")
        amp_len = amp["length"] if amp else "N/A"
        amp_start = amp["start_pos"] if amp else "N/A"
        amp_end = amp["end_pos"] if amp else "N/A"
        
        fwd_b = amp["forward_binding"] if amp else None
        rev_b = amp["reverse_binding"] if amp else None
        
        fwd_mm = fwd_b["mismatch_count"] if fwd_b else "N/A"
        fwd_3p_mm = fwd_b["three_prime_mismatches_5bp"] if fwd_b else "N/A"
        rev_mm = rev_b["mismatch_count"] if rev_b else "N/A"
        rev_3p_mm = rev_b["three_prime_mismatches_5bp"] if rev_b else "N/A"

        reasons_str = " | ".join(item.get("reasons", []))

        writer.writerow([
            item.get("seq_id", ""),
            item.get("description", ""),
            item.get("length", 0),
            item.get("classification_display", ""),
            amp_len,
            amp_start,
            amp_end,
            fwd_mm,
            fwd_3p_mm,
            rev_mm,
            rev_3p_mm,
            reasons_str
        ])

    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=primerscope_results_{job_id[:8]}.csv"}
    )


@router.get("/{job_id}/export/fasta")
def export_amplicon_fasta(job_id: str, db: Session = Depends(get_db)):
    """予測アンプリコンのMulti-FASTAダウンロード"""
    job = db.query(AnalysisJob).filter(AnalysisJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="解析結果が見つかりません。")

    res = job.get_result()
    seq_results = res.get("sequence_results", [])

    fasta_lines = []
    for item in seq_results:
        amp = item.get("primary_amplicon")
        if amp and amp.get("amplicon_sequence"):
            seq_id = item.get("seq_id", "seq")
            length = amp["length"]
            start = amp["start_pos"]
            end = amp["end_pos"]
            fasta_lines.append(f">{seq_id}_amplicon_{length}bp position:{start}..{end}")
            # 60文字ごとに改行
            seq = amp["amplicon_sequence"]
            for i in range(0, len(seq), 60):
                fasta_lines.append(seq[i : i + 60])

    fasta_text = "\n".join(fasta_lines)
    return StreamingResponse(
        io.BytesIO(fasta_text.encode("utf-8")),
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename=primerscope_amplicons_{job_id[:8]}.fasta"}
    )
