from __future__ import annotations

from pathlib import Path

from app.db import open_db
from app.time_utils import utc_now_iso


class RegistryStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    async def init(self) -> None:
        async with open_db(self.db_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    telegram_user_id INTEGER PRIMARY KEY,
                    db_path TEXT NOT NULL,
                    schema_version INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    last_seen_at TEXT NOT NULL
                )
                """
            )
            await db.commit()

    async def get_user(self, telegram_user_id: int) -> dict | None:
        async with open_db(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT telegram_user_id, db_path, schema_version, created_at, last_seen_at
                FROM users
                WHERE telegram_user_id = ?
                """,
                (telegram_user_id,),
            )
            row = await cursor.fetchone()
            if row is None:
                return None
            return dict(row)

    async def upsert_user(self, telegram_user_id: int, db_path: Path, schema_version: int) -> None:
        now = utc_now_iso()
        async with open_db(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users(telegram_user_id, db_path, schema_version, created_at, last_seen_at)
                VALUES(?, ?, ?, ?, ?)
                ON CONFLICT(telegram_user_id)
                DO UPDATE SET
                    db_path = excluded.db_path,
                    schema_version = excluded.schema_version,
                    last_seen_at = excluded.last_seen_at
                """,
                (telegram_user_id, str(db_path), schema_version, now, now),
            )
            await db.commit()

    async def touch_user(self, telegram_user_id: int) -> None:
        async with open_db(self.db_path) as db:
            await db.execute(
                "UPDATE users SET last_seen_at = ? WHERE telegram_user_id = ?",
                (utc_now_iso(), telegram_user_id),
            )
            await db.commit()

