from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_url: str = "sqlite:///data/telescope.db"
    harmonic_api_key: str | None = None
    harmonic_api_base_url: str | None = None
    public_fetch_enabled: bool = False


def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///data/telescope.db"),
        harmonic_api_key=os.getenv("HARMONIC_API_KEY") or None,
        harmonic_api_base_url=os.getenv("HARMONIC_API_BASE_URL") or None,
        public_fetch_enabled=os.getenv("PUBLIC_FETCH_ENABLED", "false").lower()
        in {"1", "true", "yes"},
    )


def sqlite_path(database_url: str | None = None) -> Path:
    url = database_url or get_settings().database_url
    if not url.startswith("sqlite:///"):
        raise ValueError("Only sqlite:/// DATABASE_URL values are supported in this MVP.")

    raw_path = url.removeprefix("sqlite:///")
    path = Path(raw_path)
    if not path.is_absolute():
        path = Path.cwd() / path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
