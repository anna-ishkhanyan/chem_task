from celery import Celery
import os

REDIS_BROKER = os.getenv("REDIS_BROKER", "redis://redis:6379/0")

celery = Celery(
    "worker",
    broker=REDIS_BROKER,
    backend=REDIS_BROKER
)

# optional settings
celery.conf.task_track_started = True
celery.conf.task_serializer = "json"
celery.conf.result_serializer = "json"
celery.conf.accept_content = ["json"]
