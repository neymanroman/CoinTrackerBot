from __future__ import annotations

from pathlib import Path

from app.constants import DEFAULT_CATEGORY_NAME
from app.db import open_db
from app.time_utils import utc_now_iso

USER_DB_SCHEMA_VERSION = 1


async def init_user_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    async with open_db(db_path) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                is_default INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
                spent_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(category_id) REFERENCES categories(id)
            )
            """
        )
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_expenses_spentat ON expenses(spent_at)"
        )
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses(category_id)"
        )

        cursor = await db.execute(
            "SELECT id FROM categories WHERE is_default = 1 LIMIT 1"
        )
        default_row = await cursor.fetchone()
        if default_row is None:
            await db.execute(
                """
                INSERT INTO categories(name, is_default, created_at)
                VALUES(?, 1, ?)
                """,
                (DEFAULT_CATEGORY_NAME, utc_now_iso()),
            )
        await db.commit()

