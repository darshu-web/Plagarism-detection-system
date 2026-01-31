from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from models.database import init_db
from api.endpoints import upload, analyze, report


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    init_db()
    print("✅ Database initialized")
    yield
    # Shutdown: Cleanup if needed
    print("🔴 Application shutting down")


# Create FastAPI app
app = FastAPI(
    title="AntiPlagiarism API",
    description="Production-grade plagiarism detection system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(analyze.router, prefix="/api", tags=["Analyze"])
app.include_router(report.router, prefix="/api", tags=["Report"])


@app.get("/")
async def root():
    return {
        "service": "AntiPlagiarism API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
