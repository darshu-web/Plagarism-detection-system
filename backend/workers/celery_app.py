from celery import Celery
from config import settings
import sys
import os
sys.path.append(os.getcwd())
print(f"DEBUG: sys.path: {sys.path}")

# Initialize Celery app
celery_app = Celery(
    "antiplagiarism",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=settings.ANALYSIS_TIMEOUT_SECONDS,
    task_soft_time_limit=settings.ANALYSIS_TIMEOUT_SECONDS - 60,
    worker_prefetch_multiplier=1,  # Fetch one task at a time
    worker_max_tasks_per_child=50   # Restart worker after 50 tasks
)

# Auto-discover tasks
celery_app.autodiscover_tasks(['workers'])
