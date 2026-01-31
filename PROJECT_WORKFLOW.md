# Advanced Plagiarism Detection System - Complete Workflow

## 🏗️ System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                    (React Frontend - Port 3000)                 │
└────────────┬────────────────────────────────────────────────────┘
             │
             │ HTTP Requests (Upload, Check Status, Download Report)
             ↓
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI BACKEND (Port 8000)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Upload     │  │   Status     │  │   Report Download    │  │
│  │   Endpoint   │  │   Endpoint   │  │   Endpoint           │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────────────┘  │
└─────────┼──────────────────┼──────────────────┼──────────────────┘
          │                  │                  │
          │                  │                  │
          ↓                  ↓                  ↓
┌─────────────────┐  ┌──────────────┐  ┌────────────────────────┐
│   PostgreSQL    │  │    Redis     │  │   MinIO (S3 Storage)   │
│   (Metadata)    │  │  (Task Queue)│  │   (Files & Reports)    │
└─────────────────┘  └──────┬───────┘  └────────────────────────┘
                            │
                            │ Celery Tasks
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                      CELERY WORKER                              │
│                (Background Processing Engine)                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  PLAGIARISM DETECTION PIPELINE            │  │
│  │                                                            │  │
│  │  1. Document Preprocessing                                │  │
│  │  2. Text Extraction & Segmentation                        │  │
│  │  3. Multi-Source Retrieval                                │  │
│  │  4. 5-Factor Similarity Analysis                          │  │
│  │  5. Anomaly Detection                                     │  │
│  │  6. Report Generation                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

See the full detailed workflow documentation at:
[`PROJECT_WORKFLOW_DETAILED.md`](file:///c:/Users/nagaj/Downloads/stage1/PROJECT_WORKFLOW_DETAILED.md)
