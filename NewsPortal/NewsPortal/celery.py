import os
from celery import Celery
from news.views import PostCreate
from celery.schedules import crontab, schedule

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NewsPortal.settings')

app = Celery('NewsPortal')

app.conf.update(
    broker_url='redis://:1233456@localhost:6379/0',
    result_backend='redis://:123456@localhost:6379/0'
)

app.config_from_object('django.conf:settings', namespace='CELERY')

app.conf.beat_schedule = {
    'action_every_monday_8am': {
        'task': 'news.tasks.message',
        'schedule': crontab(hour=8, minute=0, day_of_week='monday'),
    },
}

app.autodiscover_tasks()