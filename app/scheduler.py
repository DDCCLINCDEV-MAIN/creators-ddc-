from apscheduler.schedulers.background import BackgroundScheduler

from app.config import get_settings
from app.db import SessionLocal
from app.services.instagram import InstagramClient
from app.services.sync import run_sync


def _run_sync_job():
    settings = get_settings()
    if not settings.instagram_configured:
        return
    db = SessionLocal()
    try:
        client = InstagramClient(settings.ig_user_id, settings.ig_token, settings.graph_version)
        run_sync(db, client, settings.track_mentions, settings.track_hashtags, settings.tz_name)
    finally:
        db.close()


def create_scheduler() -> BackgroundScheduler:
    settings = get_settings()
    scheduler = BackgroundScheduler()
    scheduler.add_job(_run_sync_job, "interval", minutes=settings.sync_minutes, id="sync_job")
    return scheduler
