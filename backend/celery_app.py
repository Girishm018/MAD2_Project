from celery import Celery
from celery.schedules import crontab
from flask import Flask


def make_celery(app):
    broker_url = app.config.get("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0")
    result_backend = app.config.get("CELERY_RESULT_BACKEND", broker_url)

    celery = Celery(
        "hospital_management",
        broker=broker_url,
        backend=result_backend,
        include=["controllers.tasks"]
    )
    celery.conf.update(
        timezone=app.config.get("CELERY_TIMEZONE", "Asia/Kolkata"),
        enable_utc=app.config.get("CELERY_ENABLE_UTC", False),
        task_track_started=True,
        beat_schedule={
            "daily-patient-reminders": {
                "task": "controllers.tasks.send_daily_reminders",
               "schedule": crontab(minute="*"),
            },
            "monthly-doctor-report": {
                "task": "controllers.tasks.generate_monthly_reports",
                #"schedule": crontab(day_of_month=1, hour=9, minute=0),
                "schedule": crontab(minute="*"),
            },
        },
    )

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


# Create a minimal Flask app for Celery context
flask_app = Flask(__name__)

from controllers.config import Config
from controllers.database import db, cache

flask_app.config.from_object(Config)
db.init_app(flask_app)
cache.init_app(flask_app)

celery = make_celery(flask_app)
