import os
from dataclasses import dataclass, field


def _split_csv(value: str) -> list[str]:
    return [item.strip().lower() for item in value.split(",") if item.strip()]


@dataclass
class Settings:
    auth_user: str = field(default_factory=lambda: os.getenv("AUTH_USER", ""))
    auth_pass: str = field(default_factory=lambda: os.getenv("AUTH_PASS", ""))

    ig_user_id: str = field(default_factory=lambda: os.getenv("IG_USER_ID", ""))
    ig_token: str = field(default_factory=lambda: os.getenv("IG_TOKEN", ""))
    graph_version: str = field(default_factory=lambda: os.getenv("GRAPH_VERSION", "v23.0"))

    track_mentions: list[str] = field(
        default_factory=lambda: _split_csv(os.getenv("TRACK_MENTIONS", ""))
    )
    track_hashtags: list[str] = field(
        default_factory=lambda: _split_csv(os.getenv("TRACK_HASHTAGS", ""))
    )

    sync_minutes: int = field(default_factory=lambda: int(os.getenv("SYNC_MINUTES", "30")))
    tz_name: str = field(default_factory=lambda: os.getenv("TZ_NAME", "America/Sao_Paulo"))
    default_goal_per_month: int = field(
        default_factory=lambda: int(os.getenv("DEFAULT_GOAL_PER_MONTH", "3"))
    )
    data_dir: str = field(default_factory=lambda: os.getenv("DATA_DIR", "/data"))

    @property
    def instagram_configured(self) -> bool:
        return bool(self.ig_user_id and self.ig_token)


def get_settings() -> Settings:
    return Settings()
