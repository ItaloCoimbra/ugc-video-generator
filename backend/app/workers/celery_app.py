from celery import Celery
import os

# Carrega variaveis de ambiente
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "ugc_video_worker",
    broker=redis_url,
    backend=redis_url,
    include=["app.workers.tasks"]
)

# Configuracoes
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=1800,  # 30 minutos max
    worker_prefetch_multiplier=1,  # Processa um job por vez
    task_acks_late=True,
)
