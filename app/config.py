from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(slots=True)
class Config:
    bot_token: str
    db_registry_path: Path
    user_db_dir: Path
    timezone: str


def load_config() -> Config:
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise RuntimeError("BOT_TOKEN is not set in environment")

    db_registry_path = Path(os.getenv("DB_REGISTRY_PATH", "data/registry.db")).expanduser()
    user_db_dir = Path(os.getenv("USER_DB_DIR", "data/users")).expanduser()
    timezone = os.getenv("TZ", "Europe/Moscow").strip() or "Europe/Moscow"

    db_registry_path.parent.mkdir(parents=True, exist_ok=True)
    user_db_dir.mkdir(parents=True, exist_ok=True)

    return Config(
        bot_token=bot_token,
        db_registry_path=db_registry_path,
        user_db_dir=user_db_dir,
        timezone=timezone,
    )

