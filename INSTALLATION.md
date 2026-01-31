# Installation Guide

## Prerequisites
- Docker Desktop (recommended) OR
- Python 3.11+ and Node.js 20+

---

## Method 1: Docker (Recommended - 5 minutes)

### Step 1: Prepare Environment
```powershell
cd C:\Users\nagaj\Downloads\stage1
copy .env.example .env
```

### Step 2: Start Services
```powershell
docker-compose up -d
```

### Step 3: Verify Services
```powershell
docker-compose ps
```

You should see 7 services running:
- ✅ antiplag-postgres (port 5432)
- ✅ antiplag-redis (port 6379)
- ✅ antiplag-elasticsearch (port 9200)
- ✅ antiplag-minio (ports 9000, 9001)
- ✅ antiplag-backend (port 8000)
- ✅ antiplag-worker
- ✅ antiplag-frontend (port 3000)

### Step 4: Access Application
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001

---

## Method 2: Manual Setup (15 minutes)

### Backend Setup

```powershell
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Install advanced ML (optional but recommended)
pip install sentence-transformers transformers accelerate

# Install Tesseract OCR (download from: https://github.com/UB-Mannheim/tesseract/wiki)
```

### Frontend Setup

```powershell
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### External Services (Required for Manual Setup)

You need to run these services separately:

1. **PostgreSQL** (port 5432)
2. **Redis** (port 6379)
3. **Elasticsearch** (port 9200)
4. **MinIO** (ports 9000, 9001)

The easiest way is still Docker:
```powershell
docker-compose up -d postgres redis elasticsearch minio
```

---

## Troubleshooting

### Docker Issues

**Services won't start:**
```powershell
# Check Docker is running
docker ps

# View logs
docker-compose logs -f

# Restart services
docker-compose restart
```

**Port conflicts:**
Edit `docker-compose.yml` and change port mappings.

### Manual Setup Issues

**Module not found:**
```powershell
# Ensure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

**OCR not working:**
Install Tesseract:
https://github.com/UB-Mannheim/tesseract/wiki

**ML models download slow:**
Models will download on first use (~500MB total). Be patient on first run.

---

## Verification

Test that everything works:

```powershell
# Backend validation
cd backend
python validate_system.py

# Basic functionality test
python test_basic.py
```

---

## Quick Test

1. Open http://localhost:3000
2. Upload a PDF or DOCX file
3. Wait for analysis (~1-2 minutes)
4. View results and download report

---

## Configuration

Edit `.env` to configure:

```bash
# Database
POSTGRES_PASSWORD=changeme

# Algorithm weights
WEIGHT_LEXICAL=0.45
WEIGHT_SEMANTIC=0.40
WEIGHT_PARAPHRASE=0.10
WEIGHT_CITATION=0.05

# API keys (optional)
SEMANTIC_SCHOLAR_API_KEY=
CROSSREF_MAILTO=your-email@example.com
```

---

## Next Steps

1. Upload test documents
2. Review similarity scores
3. Configure weights to tune detection
4. Add custom academic APIs (optional)
5. Deploy to production (see DEPLOYMENT.md)
