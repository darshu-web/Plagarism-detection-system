# Docker Commands - Advanced Plagiarism Detection System

## 🚀 Quick Start (Recommended)

### 1. Start All Services

```bash
# From project root directory
cd c:\Users\nagaj\Downloads\stage1

# Build and start all containers
docker-compose up -d --build
```

### 2. Check Service Status

```bash
docker-compose ps
```

Expected output:
```
NAME                   STATUS              PORTS
antiplag-backend       Up                  0.0.0.0:8000->8000/tcp
antiplag-worker        Up
antiplag-frontend      Up                  0.0.0.0:3000->80/tcp
antiplag-postgres      Up (healthy)        0.0.0.0:5432->5432/tcp
antiplag-redis         Up (healthy)        0.0.0.0:6379->6379/tcp
antiplag-minio         Up (healthy)        0.0.0.0:9000-9001->9000-9001/tcp
```

### 3. View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f worker
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001 (admin/admin)

---

## 🛠️ Individual Docker Commands

### Build Services

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build backend
docker-compose build worker
docker-compose build frontend
```

### Start/Stop Services

```bash
# Start all
docker-compose up -d

# Start specific service
docker-compose up -d backend

# Stop all
docker-compose down

# Stop and remove volumes (CAUTION: deletes data)
docker-compose down -v
```

### Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
docker-compose restart worker
```

---

## 🔧 Debugging Commands

### Execute Commands in Container

```bash
# Access backend shell
docker exec -it antiplag-backend bash

# Access worker shell
docker exec -it antiplag-worker bash

# Run Python in backend
docker exec -it antiplag-backend python

# Test imports
docker exec -it antiplag-backend python -c "from similarity.semantic_similarity import SemanticSimilarity; print('✅ OK')"
```

### Database Commands

```bash
# Access PostgreSQL
docker exec -it antiplag-postgres psql -U postgres -d antiplagiarism

# Run migrations
docker exec -it antiplag-backend alembic upgrade head
```

### Check Service Health

```bash
# Backend health
curl http://localhost:8000/health

# Redis health
docker exec -it antiplag-redis redis-cli ping
```

---

## 📦 Model Download (First Time Setup)

The Docker image will automatically download models on first build. If you need to re-download:

```bash
# Download sentence-transformers models
docker exec -it antiplag-backend python -c "
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('sentence-transformers/paraphrase-MiniLM-L6-v2')
print('✅ Model downloaded')
"

# Download spaCy model (already in Dockerfile)
docker exec -it antiplag-backend python -m spacy download en_core_web_sm
```

---

## 🌐 Alternative: Run Without Docker

If Docker is slow or causing issues:

### Backend

```bash
cd backend

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Start PostgreSQL, Redis, MinIO manually or use Docker for them only
docker-compose up -d postgres redis minio

# Run backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Run worker (separate terminal)
celery -A workers.celery_app worker --loglevel=info
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

---

## 🧪 Testing in Docker

```bash
# Run pytest in backend container
docker exec -it antiplag-backend pytest tests/ -v

# Run specific test
docker exec -it antiplag-backend pytest tests/test_citation_detection.py -v
```

---

## 🔄 Update After Code Changes

### Backend/Worker Changes

```bash
# Rebuild backend and worker
docker-compose up -d --build backend worker

# Or just restart (if no new dependencies)
docker-compose restart backend worker
```

### Frontend Changes

```bash
# Rebuild frontend
docker-compose up -d --build frontend
```

### Requirements.txt Changes

```bash
# Full rebuild required
docker-compose down
docker-compose build --no-cache backend worker
docker-compose up -d
```

---

## 🗑️ Cleanup Commands

### Remove Containers

```bash
# Stop and remove containers
docker-compose down

# Remove containers and volumes
docker-compose down -v

# Remove containers, volumes, and images
docker-compose down -v --rmi all
```

### Clean Docker System

```bash
# Remove unused containers, networks, images
docker system prune -a

# Remove all volumes (CAUTION!)
docker volume prune
```

---

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Check what's using port 8000
netstat -ano | findstr :8000

# Kill process (Windows)
taskkill /PID <PID> /F

# Or change port in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead
```

### Container Keeps Restarting

```bash
# Check logs for errors
docker-compose logs backend

# Common issues:
# 1. Database not ready -> wait for healthcheck
# 2. Missing dependencies -> rebuild with --no-cache
# 3. Model download failed -> check internet connection
```

### Out of Memory

```bash
# Increase Docker memory limit (Docker Desktop Settings)
# Minimum: 4GB RAM
# Recommended: 8GB RAM for model loading
```

### Models Not Found

```bash
# Re-download models
docker exec -it antiplag-backend python download_models.py

# Or rebuild image
docker-compose build --no-cache backend
```

---

## 📊 Monitor Resources

```bash
# CPU and memory usage
docker stats

# Specific container
docker stats antiplag-backend
```

---

## ⚡ Performance Tips

1. **Use Volume Mounts for Development**:
   ```yaml
   volumes:
     - ./backend:/app
     - model_cache:/root/.cache  # Cache models between rebuilds
   ```

2. **Pre-download Models**:
   Models are cached in `model_cache` volume, so they don't re-download on restart.

3. **Use Multi-stage Builds** (Future optimization):
   Build dependencies in one stage, copy only needed files to final image.

---

## 🎯 Production Deployment

```bash
# Build for production
docker-compose -f docker-compose.prod.yml build

# Start with resource limits
docker-compose -f docker-compose.prod.yml up -d

# Scale workers
docker-compose -f docker-compose.prod.yml up -d --scale worker=3
```

---

## Summary

**Most Common Commands:**

```bash
# Start everything
docker-compose up -d --build

# View logs
docker-compose logs -f backend

# Restart after code change
docker-compose restart backend worker

# Stop everything
docker-compose down

# Clean everything
docker-compose down -v
```

**Access Points:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs
- MinIO: http://localhost:9001
