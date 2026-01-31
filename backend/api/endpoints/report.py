from fastapi import APIRouter, HTTPException, Depends, Response
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
import json

from models.database import get_db, Job, Document, JobStatus, Match, Paragraph
from models.storage import storage

router = APIRouter()


@router.get("/report/{job_id}")
async def get_report(job_id: str, db: Session = Depends(get_db)):
    """
    Get plagiarism analysis report in JSON format.
    Returns overall similarity, matches, and per-paragraph breakdown.
    """
    
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    document = db.query(Document).filter(Document.job_id == job_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # If analysis not complete, return current status
    if job.status != JobStatus.COMPLETED:
        return {
            "job_id": job.id,
            "status": job.status,
            "progress_percent": job.progress_percent,
            "current_step": job.current_step,
            "error_message": job.error_message,
            "analysis_complete": False
        }
    
    # Get matches
    matches = db.query(Match).filter(Match.document_id == document.id).all()
    
    # Get paragraphs
    paragraphs = db.query(Paragraph).filter(Paragraph.document_id == document.id).order_by(Paragraph.paragraph_index).all()
    
    # Build response
    return {
        "job_id": job.id,
        "document_id": document.id,
        "status": job.status,
        "analysis_complete": True,
        "document_info": {
            "filename": document.original_filename,
            "file_type": document.file_type,
            "char_count": document.char_count,
            "word_count": document.word_count,
            "metadata": document.doc_metadata
        },
        "overall_similarity_percent": document.overall_similarity_percent or 0,
        "top_sources": document.top_sources or [],
        "matches": [
            {
                "id": match.id,
                "span_start": match.span_start,
                "span_end": match.span_end,
                "matched_text": match.matched_text,
                "source_url": match.source_url,
                "source_title": match.source_title,
                "source_type": match.source_type,
                "source_snippet": match.source_snippet,
                "lexical_score": match.lexical_score,
                "semantic_score": match.semantic_score,
                "paraphrase_score": match.paraphrase_score,
                "citation_match_flag": match.citation_match_flag,
                "span_score": match.span_score,
                "match_type": match.match_type
            }
            for match in matches
        ],
        "per_paragraph": [
            {
                "index": para.paragraph_index,
                "text": para.text_content,
                "char_start": para.char_start,
                "char_end": para.char_end,
                "similarity_percent": para.similarity_percent
            }
            for para in paragraphs
        ],
        "created_at": job.created_at,
        "completed_at": job.completed_at
    }


@router.get("/download/{job_id}")
async def download_report(
    job_id: str,
    format: str = "pdf",  # pdf, zip, json
    db: Session = Depends(get_db)
):
    """
    Download generated report in specified format.
    Formats: pdf, zip, json
    """
    
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Analysis not yet completed")
    
    document = db.query(Document).filter(Document.job_id == job_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Get the appropriate file path
    if format == "pdf":
        if not document.pdf_report_path:
            # Generate PDF on-the-fly if missing
            try:
                from reporting.pdf_generator import PDFReportGenerator
                pdf_gen = PDFReportGenerator()
                pdf_bytes = pdf_gen.generate(document, job_id)
                
                pdf_path = storage.upload_file(pdf_bytes, f"reports/{job_id}/report.pdf", "application/pdf")
                
                # Update DB
                document.pdf_report_path = pdf_path
                db.commit()
                db.refresh(document)
            except Exception as e:
                print(f"Error generating PDF on-the-fly: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")

        file_path = document.pdf_report_path
        content_type = "application/pdf"
        filename = f"plagiarism_report_{job_id}.pdf"
    
    elif format == "zip":
        if not document.zip_report_path:
            raise HTTPException(status_code=404, detail="ZIP report not generated")
        file_path = document.zip_report_path
        content_type = "application/zip"
        filename = f"plagiarism_report_{job_id}.zip"
    
    elif format == "json":
        if not document.json_report_path:
            raise HTTPException(status_code=404, detail="JSON report not generated")
        file_path = document.json_report_path
        content_type = "application/json"
        filename = f"plagiarism_report_{job_id}.json"
    
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use: pdf, zip, or json")
    
    # Extract object name from path (format: bucket/object_name)
    object_name = file_path.split('/', 1)[1] if '/' in file_path else file_path
    
    # Download from storage
    try:
        file_data = storage.download_file(object_name)
        
        return Response(
            content=file_data,
            media_type=content_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to download report: {str(e)}")
