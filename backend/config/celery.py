from celery import Celery
from celery.signals import setup_logging

from config import configure

configure()
app = Celery("forma")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@setup_logging.connect
def keep_django_logging(**kwargs):
    """Django owns the allowlisted JSON handlers."""
