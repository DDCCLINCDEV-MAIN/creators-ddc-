from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.auth import require_auth
from app.config import get_settings
from app.db import get_db
from app.models.creator import Creator
from app.services.instagram import InstagramClient
from app.services.summary import build_month_summary, current_month_ref
from app.services.sync import run_sync

router = APIRouter(dependencies=[Depends(require_auth)])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def dashboard(request: Request, month: str | None = None, db: Session = Depends(get_db)):
    settings = get_settings()
    month_ref = month or current_month_ref(settings.tz_name)
    summary = build_month_summary(db, month_ref, settings.tz_name)
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "summary": summary,
            "month_ref": month_ref,
            "settings": settings,
        },
    )


@router.post("/creators")
def create_creator(
    name: str = Form(...),
    instagram_username: str = Form(...),
    goal_per_month: int | None = Form(None),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    username = instagram_username.strip().lstrip("@").lower()
    existing = db.query(Creator).filter_by(instagram_username=username).one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Essa criadora ja esta cadastrada")

    creator = Creator(
        name=name.strip(),
        instagram_username=username,
        goal_per_month=goal_per_month or settings.default_goal_per_month,
    )
    db.add(creator)
    db.commit()
    return RedirectResponse(url="/", status_code=303)


@router.post("/creators/{creator_id}/toggle")
def toggle_creator(creator_id: int, db: Session = Depends(get_db)):
    creator = db.get(Creator, creator_id)
    if not creator:
        raise HTTPException(status_code=404, detail="Criadora nao encontrada")
    creator.active = not creator.active
    db.commit()
    return RedirectResponse(url="/", status_code=303)


@router.post("/creators/{creator_id}/delete")
def delete_creator(creator_id: int, db: Session = Depends(get_db)):
    creator = db.get(Creator, creator_id)
    if not creator:
        raise HTTPException(status_code=404, detail="Criadora nao encontrada")
    db.delete(creator)
    db.commit()
    return RedirectResponse(url="/", status_code=303)


@router.post("/sync")
def sync_now(db: Session = Depends(get_db)):
    settings = get_settings()
    if not settings.instagram_configured:
        raise HTTPException(status_code=400, detail="Instagram nao configurado")
    client = InstagramClient(settings.ig_user_id, settings.ig_token, settings.graph_version)
    run_sync(db, client, settings.track_mentions, settings.track_hashtags, settings.tz_name)
    return RedirectResponse(url="/", status_code=303)
