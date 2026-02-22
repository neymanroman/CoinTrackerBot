from __future__ import annotations

from pathlib import Path

from app.runtime import get_runtime


async def ensure_user_db(telegram_user_id: int) -> Path:
    runtime = get_runtime()
    return await runtime.ensure_user_db(telegram_user_id)

