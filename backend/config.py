from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:changeme@localhost:5432/antiplagiarism"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Elasticsearch
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    
    # MinIO/S3
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "antiplagiarism"
    MINIO_SECURE: bool = False
    
    # API Keys
    SEMANTIC_SCHOLAR_API_KEY: Optional[str] = None
    CROSSREF_MAILTO: str = "info@example.com"
    ARXIV_API_KEY: Optional[str] = None
    BING_SEARCH_KEY: Optional[str] = None
    GOOGLE_SEARCH_API_KEY: Optional[str] = None
    GOOGLE_SEARCH_ENGINE_ID: Optional[str] = None
    
    # Similarity Algorithm Weights (5-Factor Model)
    WEIGHT_SEMANTIC: float = 0.35      # Semantic similarity (paraphrase detection)
    WEIGHT_LEXICAL: float = 0.25       # Lexical overlap (copy-paste detection)
    WEIGHT_STYLOMETRIC: float = 0.15   # Style consistency (patch-writing detection)
    WEIGHT_KNOWLEDGE_GRAPH: float = 0.15  # Structural similarity
    WEIGHT_CITATION: float = 0.10      # Citation sequence alignment
    
    # Semantic Model Selection
    # Options: 'paraphrase-mini', 'paraphrase-mpnet', 'mpnet', 'minilm-l6', 'minilm-l12'
    SEMANTIC_MODEL: str = "paraphrase-mini"  # Best for English paraphrase detection
    
    # Advanced Feature Toggles
    ENABLE_STYLOMETRIC: bool = True
    ENABLE_CITATION_DETECTION: bool = True
    ENABLE_KNOWLEDGE_GRAPH: bool = True
    ENABLE_ANOMALY_DETECTION: bool = True
    
    # Web Retrieval Parameters
    MAX_WEB_SOURCES: int = 50          # Maximum sources to retrieve and analyze
    PRIORITIZE_WIKIPEDIA: bool = True  # Give higher weight to Wikipedia sources
    WIKIPEDIA_WEIGHT: float = 1.5      # Quality score multiplier for Wikipedia
    EDU_GOV_WEIGHT: float = 3.0        # Quality score for .edu and .gov domains
    
    # Retrieval Parameters
    TOP_K_BM25: int = 100
    TOP_K_FAISS: int = 200
    TOP_K_RERANK: int = 50
    
    # Application Settings
    MAX_UPLOAD_SIZE_MB: int = 50
    ANALYSIS_TIMEOUT_SECONDS: int = 600
    RETENTION_DAYS: int = 30
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:80"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

