from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from models.database import get_db, Job, Document, JobStatus
from workers.tasks import analyze_document_task

router = APIRouter()


class AnalyzeRequest(BaseModel):
    job_id: str
    options: Optional[dict] = None  # For custom weights, top_k values, etc.


@router.post("/analyze")
async def analyze_document(request: AnalyzeRequest, db: Session = Depends(get_db)):
    """
    Start plagiarism analysis for an uploaded document.
    This triggers the async worker pipeline.
    """
    
    job = db.query(Job).filter(Job.id == request.job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status not in [JobStatus.QUEUED, JobStatus.FAILED]:
        raise HTTPException(
            status_code=400,
            detail=f"Job is already {job.status}. Cannot restart analysis."
        )
    
    document = db.query(Document).filter(Document.job_id == request.job_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found for this job")
    
    # Update job status
    job.status = JobStatus.PREPROCESSING
    job.current_step = "Starting analysis pipeline"
    job.progress_percent = 0
    db.commit()
    
    # Trigger async analysis task
    analyze_document_task.delay(request.job_id, request.options or {})
    
    return {
        "job_id": job.id,
        "status": "Analysis started",
        "message": "Document analysis has been queued. Check status with GET /api/report/{job_id}"
    }


@router.get("/analyze/{job_id}/status")
async def get_analysis_status(job_id: str, db: Session = Depends(get_db)):
    """Get current analysis status and progress"""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.id,
        "status": job.status,
        "progress_percent": job.progress_percent,
        "current_step": job.current_step,
        "error_message": job.error_message
    }
