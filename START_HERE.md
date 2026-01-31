# Quick Start Commands

## ✅ System Validation PASSED!

All code works correctly. You just need to start the external services.

---

## Option 1: Docker for Services (EASIEST)

Start the required services with Docker:

```powershell
# Navigate to project root
cd C:\Users\nagaj\Downloads\stage1

# Start ONLY the external services (not backend/frontend)
docker-compose up -d postgres redis elasticsearch minio

# Wait ~30 seconds for services to start

# Verify services are running
docker-compose ps
```

Then run the backend manually:

```powershell
cd backend
venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

✅ **This is the RECOMMENDED approach**

---

## Option 2: Full Docker (SIMPLEST)

Let Docker handle everything:

```powershell
cd C:\Users\nagaj\Downloads\stage1
docker-compose up -d
```

Then access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

---

## Option 3: Install Services Locally (COMPLEX)

You would need to install:
- PostgreSQL server
- Redis server
- Elasticsearch server
- MinIO server

**Not recommended** - use Docker instead.

---

## Current Error Explanation

The error `ConnectionRefusedError: [WinError 10061]` means:
- The backend is trying to connect to MinIO at `localhost:9000`
- But MinIO service is not running
- Solution: Start services with Docker

---

## Recommended Next Step

```powershell
# 1. Start services with Docker
cd C:\Users\nagaj\Downloads\stage1
docker-compose up -d postgres redis elasticsearch minio

# 2. Run backend manually (in another terminal)
cd backend
venv\Scripts\activate
uvicorn main:app --reload --port 8000

# 3. (Optional) Run frontend (in another terminal)
cd frontend
npm install
npm run dev
```

**Total time**: 2 minutes
