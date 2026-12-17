from app.models.creator import Creator
from app.services.sync import run_sync


class FakeInstagramClient:
    def __init__(self, media_by_username, errors=None):
        self.media_by_username = media_by_username
        self.errors = errors or {}

    def get_creator_media(self, username):
        if username in self.errors:
            from app.services.instagram import InstagramAPIError

            raise InstagramAPIError(self.errors[username])
        return self.media_by_username.get(username, [])


def _media(media_id, caption, timestamp="2024-01-15T12:00:00+0000", likes=10, comments=2):
    return {
        "id": media_id,
        "caption": caption,
        "media_type": "IMAGE",
        "media_url": "https://example.com/img.jpg",
        "permalink": f"https://instagram.com/p/{media_id}",
        "thumbnail_url": None,
        "timestamp": timestamp,
        "like_count": likes,
        "comments_count": comments,
    }


def test_run_sync_saves_only_matching_posts(db_session):
    creator = Creator(name="Ana", instagram_username="ana", goal_per_month=3)
    db_session.add(creator)
    db_session.commit()

    client = FakeInstagramClient(
        {
            "ana": [
                _media("1", "Hoje treinei com @ddc.fisioativa"),
                _media("2", "Dia qualquer sem mencao"),
            ]
        }
    )
    run_sync(db_session, client, ["ddc.fisioativa"], ["ddcclinic"], "America/Sao_Paulo")

    from app.models.post import Post

    posts = db_session.query(Post).all()
    assert len(posts) == 1
    assert posts[0].ig_media_id == "1"


def test_run_sync_organizes_by_local_month(db_session):
    creator = Creator(name="Ana", instagram_username="ana", goal_per_month=3)
    db_session.add(creator)
    db_session.commit()

    client = FakeInstagramClient(
        {"ana": [_media("1", "Com @ddc.fisioativa", timestamp="2024-01-31T23:00:00+0000")]}
    )
    run_sync(db_session, client, ["ddc.fisioativa"], [], "America/Sao_Paulo")

    from app.models.post import Post

    post = db_session.query(Post).one()
    assert post.month_ref == "2024-01"


def test_sync_is_idempotent_and_updates_metrics(db_session):
    creator = Creator(name="Ana", instagram_username="ana", goal_per_month=3)
    db_session.add(creator)
    db_session.commit()

    client = FakeInstagramClient(
        {"ana": [_media("1", "Com @ddc.fisioativa", likes=5)]}
    )
    run_sync(db_session, client, ["ddc.fisioativa"], [], "America/Sao_Paulo")

    client.media_by_username["ana"][0]["like_count"] = 50
    run_sync(db_session, client, ["ddc.fisioativa"], [], "America/Sao_Paulo")

    from app.models.post import Post

    posts = db_session.query(Post).all()
    assert len(posts) == 1
    assert posts[0].like_count == 50


def test_sync_records_error_per_creator_without_stopping_others(db_session):
    ana = Creator(name="Ana", instagram_username="ana", goal_per_month=3)
    bia = Creator(name="Bia", instagram_username="bia", goal_per_month=3)
    db_session.add_all([ana, bia])
    db_session.commit()

    client = FakeInstagramClient(
        {"bia": [_media("1", "Com @ddc.fisioativa")]},
        errors={"ana": "conta nao encontrada"},
    )
    run_sync(db_session, client, ["ddc.fisioativa"], [], "America/Sao_Paulo")

    db_session.refresh(ana)
    db_session.refresh(bia)
    assert ana.last_sync_error == "conta nao encontrada"
    assert bia.last_sync_error is None

    from app.models.post import Post

    assert db_session.query(Post).count() == 1


def test_sync_ignores_inactive_creators(db_session):
    creator = Creator(
        name="Ana", instagram_username="ana", goal_per_month=3, active=False
    )
    db_session.add(creator)
    db_session.commit()

    client = FakeInstagramClient({"ana": [_media("1", "Com @ddc.fisioativa")]})
    log = run_sync(db_session, client, ["ddc.fisioativa"], [], "America/Sao_Paulo")

    assert log.creators_checked == 0
    from app.models.post import Post

    assert db_session.query(Post).count() == 0
