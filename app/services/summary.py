from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.creator import Creator
from app.models.post import Post

STATUS_COMPLETO = "completo"
STATUS_EM_ANDAMENTO = "em_andamento"
STATUS_ATRASADO = "atrasado"


def current_month_ref(tz_name: str) -> str:
    return datetime.now(ZoneInfo(tz_name)).strftime("%Y-%m")


def post_count_for_month(db: Session, creator_id: int, month_ref: str) -> int:
    return (
        db.query(func.count(Post.id))
        .filter(Post.creator_id == creator_id, Post.month_ref == month_ref)
        .scalar()
        or 0
    )


def status_for_month(count: int, goal: int, month_ref: str, tz_name: str) -> str:
    if count >= goal:
        return STATUS_COMPLETO
    if month_ref >= current_month_ref(tz_name):
        return STATUS_EM_ANDAMENTO
    return STATUS_ATRASADO


def build_month_summary(db: Session, month_ref: str, tz_name: str) -> list[dict]:
    rows = []
    creators = db.query(Creator).order_by(Creator.name).all()
    for creator in creators:
        count = post_count_for_month(db, creator.id, month_ref)
        posts = (
            db.query(Post)
            .filter(Post.creator_id == creator.id, Post.month_ref == month_ref)
            .order_by(Post.posted_at.desc())
            .all()
        )
        rows.append(
            {
                "creator": creator,
                "count": count,
                "status": status_for_month(count, creator.goal_per_month, month_ref, tz_name),
                "posts": posts,
            }
        )
    return rows
