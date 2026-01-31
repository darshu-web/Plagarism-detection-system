from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
import uuid
from pathlib import Path

from models.database import get_db, Job, Document, JobStatus
from models.storage import storage
from config import settings

router = APIRouter()


@router.post("/upload")
async def upload_document(
    file: Optional[UploadFile] = File(None),
    url: Optional[str] = Form(None),
    user_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload a document for plagiarism analysis.
    Accepts either a file upload or a URL.
    """
    
    if not file and not url:
        raise HTTPException(status_code=400, detail="Either file or URL must be provided")
    
    if file and url:
        raise HTTPException(status_code=400, detail="Provide either file or URL, not both")
    
    # Generate IDs
    job_id = str(uuid.uuid4())
    doc_id = str(uuid.uuid4())
    
    # Handle file upload
    if file:
        # Validate file type
        allowed_extensions = {'.pdf', '.docx', '.txt', '.md'}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not supported. Allowed: {allowed_extensions}"
            )
        
        # Check file size
        file_data = await file.read()
        file_size_mb = len(file_data) / (1024 * 1024)
        
        if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
            raise HTTPException(
                status_code=400,
                detail=f"File size ({file_size_mb:.2f}MB) exceeds maximum ({settings.MAX_UPLOAD_SIZE_MB}MB)"
            )
        
        # Upload to storage
        object_name = f"uploads/{job_id}/{file.filename}"
        storage_path = storage.upload_file(file_data, object_name, file.content_type)
        
        # Create database records
        job = Job(
            id=job_id,
            user_id=user_id,
            status=JobStatus.QUEUED,
            current_step="File uploaded, queued for processing"
        )
        
        document = Document(
            id=doc_id,
            job_id=job_id,
            original_filename=file.filename,
            file_type=file_ext.lstrip('.'),
            file_path=storage_path,
            source_url=None
        )
    
    # Handle URL
    else:
        # Create database records
        job = Job(
            id=job_id,
            user_id=user_id,
            status=JobStatus.QUEUED,
            current_step="URL submitted, queued for processing"
        )
        
        document = Document(
            id=doc_id,
            job_id=job_id,
            original_filename=f"url_document_{doc_id}.txt",
            file_type="url",
            file_path=f"urls/{job_id}/content.txt",  # Will be populated later
            source_url=url
        )
    
    db.add(job)
    db.add(document)
    db.commit()
    db.refresh(job)
    
    return {
        "job_id": job_id,
        "document_id": doc_id,
        "status": job.status,
        "message": "Document uploaded successfully. Use POST /api/analyze to start analysis."
    }


@router.get("/upload/{job_id}")
async def get_upload_status(job_id: str, db: Session = Depends(get_db)):
    """Get upload/job status"""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    document = db.query(Document).filter(Document.job_id == job_id).first()
    
    return {
        "job_id": job.id,
        "status": job.status,
        "progress_percent": job.progress_percent,
        "current_step": job.current_step,
        "error_message": job.error_message,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
        "completed_at": job.completed_at,
        "document": {
            "id": document.id if document else None,
            "filename": document.original_filename if document else None,
            "file_type": document.file_type if document else None
        } if document else None
    }
