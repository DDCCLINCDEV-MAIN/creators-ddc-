from datetime import datetime, timezone

from zoneinfo import ZoneInfo
from sqlalchemy.orm import Session

from app.models.creator import Creator
from app.models.post import Post
from app.models.sync_log import SyncLog
from app.services.instagram import InstagramAPIError, InstagramClient
from app.services.matching import compute_matches


def _month_ref(timestamp_str: str, tz_name: str) -> tuple[str, datetime]:
    posted_at = datetime.strptime(timestamp_str[:19], "%Y-%m-%dT%H:%M:%S").replace(
        tzinfo=timezone(_parse_offset(timestamp_str))
    )
    local = posted_at.astimezone(ZoneInfo(tz_name))
    return local.strftime("%Y-%m"), posted_at


def _parse_offset(timestamp_str: str) -> any:
    # formato IG: 2024-01-31T23:00:00+0000
    sign = 1
    offset_part = timestamp_str[19:]
    if not offset_part:
        return timezone.utc.utcoffset(None)
    if offset_part.startswith("-"):
        sign = -1
    offset_part = offset_part.lstrip("+-")
    hours = int(offset_part[0:2])
    minutes = int(offset_part[2:4]) if len(offset_part) >= 4 else 0
    from datetime import timedelta

    return timedelta(hours=sign * hours, minutes=sign * minutes)


def sync_creator(
    db: Session,
    creator: Creator,
    ig_client: InstagramClient,
    mentions: list[str],
    hashtags: list[str],
    tz_name: str,
) -> tuple[int, int]:
    found = 0
    new = 0
    try:
        media_items = ig_client.get_creator_media(creator.instagram_username)
    except InstagramAPIError as exc:
        creator.last_sync_error = str(exc)
        creator.last_synced_at = datetime.now(timezone.utc)
        return found, new

    for item in media_items:
        caption = item.get("caption")
        match = compute_matches(caption, mentions, hashtags)
        if not match.matched:
            continue

        found += 1
        month_ref, posted_at = _month_ref(item["timestamp"], tz_name)

        existing = db.query(Post).filter_by(ig_media_id=item["id"]).one_or_none()
        if existing is None:
            existing = Post(ig_media_id=item["id"], creator_id=creator.id)
            db.add(existing)
            new += 1

        existing.creator_id = creator.id
        existing.permalink = item.get("permalink")
        existing.caption = caption
        existing.media_type = item.get("media_type")
        existing.media_url = item.get("media_url")
        existing.thumbnail_url = item.get("thumbnail_url")
        existing.like_count = item.get("like_count", 0)
        existing.comments_count = item.get("comments_count", 0)
        existing.posted_at = posted_at
        existing.month_ref = month_ref
        existing.matched_mention = match.matched_mention
        existing.matched_hashtags = ",".join(match.matched_hashtags) or None

    creator.last_sync_error = None
    creator.last_synced_at = datetime.now(timezone.utc)
    return found, new


def run_sync(db: Session, ig_client: InstagramClient, mentions: list[str], hashtags: list[str], tz_name: str) -> SyncLog:
    log = SyncLog(status="running")
    db.add(log)
    db.commit()

    creators_checked = 0
    posts_found = 0
    new_posts = 0
    error_message = None

    try:
        creators = db.query(Creator).filter_by(active=True).all()
        for creator in creators:
            creators_checked += 1
            found, new = sync_creator(db, creator, ig_client, mentions, hashtags, tz_name)
            posts_found += found
            new_posts += new
            db.commit()
        log.status = "ok"
    except Exception as exc:  # erro inesperado na rodada inteira
        log.status = "error"
        error_message = str(exc)
    finally:
        log.finished_at = datetime.now(timezone.utc)
        log.creators_checked = creators_checked
        log.posts_found = posts_found
        log.new_posts = new_posts
        log.error_message = error_message
        db.commit()

    return log
