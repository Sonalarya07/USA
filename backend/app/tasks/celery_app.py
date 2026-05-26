from celery import Celery
from ..core.config import settings

celery_app = Celery(
    "usa_search",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.search_tasks", "app.tasks.alert_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="America/New_York",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "check-price-alerts-every-hour": {
            "task": "app.tasks.alert_tasks.check_price_alerts",
            "schedule": 3600.0,
        },
        "refresh-popular-searches-daily": {
            "task": "app.tasks.search_tasks.refresh_popular_searches",
            "schedule": 86400.0,
        },
    },
)
