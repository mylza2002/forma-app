from celery import Celery

from config import configure

configure()
app = Celery("forma")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
