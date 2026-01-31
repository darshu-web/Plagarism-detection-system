# Quick Start Guide

## Prerequisites
- Docker Desktop installed and running
- 8GB+ RAM available
- Ports 3000, 5432, 6379, 8000, 9000, 9001, 9200 available

## 1. Start the System

```powershell
cd c:\Users\nagaj\Downloads\stage1

# Copy environment template
copy .env.example .env

# Start all services
docker-compose up -d

# Wait ~60 seconds for all services to be healthy
docker-compose ps
```

## 2. Access the Application

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **MinIO Console**: http://localhost:9001 (admin/minioadmin)

## 3. Upload a Document

1. Open http://localhost:3000
2. Drag and drop a PDF/DOCX file
3. Wait for analysis to complete (~1-2 min)
4. View results and download reports

## 4. Stop the System

```powershell
docker-compose down
```

## Troubleshooting

**Services won't start**:
```powershell
# Check Docker Desktop is running
docker ps

# View logs
docker-compose logs
```

**Port conflicts**:
Edit `docker-compose.yml` to change port mappings.

**Database errors**:
```powershell
# Reset database
docker-compose down -v
docker-compose up -d
```
