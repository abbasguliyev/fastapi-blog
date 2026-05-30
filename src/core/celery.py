from celery import Celery
from core.settings import settings

BROKER_URL = settings.BROKER_URL
BACKEND_URL = settings.BACKEND_URL

celery_app = Celery(
    "fastapi-blog",
    broker=BROKER_URL,
    backend=BACKEND_URL
)

from user import tasks

celery_app.conf.update(
    beat_schedule = {

    }
)