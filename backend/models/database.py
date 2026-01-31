from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import enum

from config import settings

# Create engine
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Enums
class JobStatus(str, enum.Enum):
    QUEUED = "queued"
    PREPROCESSING = "preprocessing"
    RETRIEVING = "retrieving"
    SCORING = "scoring"
    GENERATING_REPORT = "generating_report"
    COMPLETED = "completed"
    FAILED = "failed"


class SourceType(str, enum.Enum):
    INTERNET = "internet"
    PUBLICATION = "publication"
    STUDENT_PAPER = "student_paper"


class MatchType(str, enum.Enum):
    EXACT = "exact"
    PARAPHRASE = "paraphrase"
    SEMANTIC = "semantic"


# Models
class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=True, index=True)
    status = Column(SQLEnum(JobStatus), default=JobStatus.QUEUED, nullable=False)
    progress_percent = Column(Float, default=0.0)
    current_step = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    document = relationship("Document", back_populates="job", uselist=False, cascade="all, delete-orphan")
    

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, index=True)
    job_id = Column(String, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # File information
    original_filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, docx, txt, url
    file_path = Column(String, nullable=False)  # MinIO path
    source_url = Column(String, nullable=True)  # If uploaded from URL
    
    # Extracted content
    text_content = Column(Text, nullable=True)
    char_count = Column(Integer, default=0)
    word_count = Column(Integer, default=0)
    
    # Metadata (renamed from 'metadata' to avoid SQLAlchemy reserved name)
    doc_metadata = Column(JSON, nullable=True)  # title, authors, date, etc.
    
    # Analysis results
    overall_similarity_percent = Column(Float, nullable=True)
    top_sources = Column(JSON, nullable=True)  # List of top matched sources
    
    # Report paths
    pdf_report_path = Column(String, nullable=True)
    zip_report_path = Column(String, nullable=True)
    json_report_path = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    job = relationship("Job", back_populates="document")
    matches = relationship("Match", back_populates="document", cascade="all, delete-orphan")
    paragraphs = relationship("Paragraph", back_populates="document", cascade="all, delete-orphan")


class Paragraph(Base):
    __tablename__ = "paragraphs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    
    paragraph_index = Column(Integer, nullable=False)
    text_content = Column(Text, nullable=False)
    char_start = Column(Integer, nullable=False)
    char_end = Column(Integer, nullable=False)
    
    similarity_percent = Column(Float, default=0.0)
    
    # Relationships
    document = relationship("Document", back_populates="paragraphs")
    matches = relationship("Match", back_populates="paragraph", cascade="all, delete-orphan")


class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    paragraph_id = Column(Integer, ForeignKey("paragraphs.id", ondelete="CASCADE"), nullable=True, index=True)
    
    # Span information
    span_start = Column(Integer, nullable=False)  # Character offset in document
    span_end = Column(Integer, nullable=False)
    matched_text = Column(Text, nullable=False)
    
    # Source information
    source_url = Column(String, nullable=False)
    source_title = Column(String, nullable=True)
    source_type = Column(SQLEnum(SourceType), nullable=False)
    source_doi = Column(String, nullable=True)
    source_snippet = Column(Text, nullable=True)  # Matched snippet from source
    
    # Scores
    lexical_score = Column(Float, default=0.0)
    semantic_score = Column(Float, default=0.0)
    paraphrase_score = Column(Float, default=0.0)
    citation_match_flag = Column(Integer, default=0)  # 0 or 1
    span_score = Column(Float, default=0.0)  # Combined weighted score
    
    # Match type
    match_type = Column(SQLEnum(MatchType), nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    document = relationship("Document", back_populates="matches")
    paragraph = relationship("Paragraph", back_populates="matches")


# Create all tables
def init_db():
    Base.metadata.create_all(bind=engine)


# Dependency for FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
