from __future__ import annotations

from pathlib import Path
from sqlite3 import IntegrityError

from app.db import open_db
from app.time_utils import utc_now_iso


async def list_categories(db_path: Path) -> list[dict]:
    async with open_db(db_path) as db:
        cursor = await db.execute(
            """
            SELECT id, name, is_default
            FROM categories
            ORDER BY is_default DESC, name COLLATE NOCASE ASC
            """
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def list_deletable_categories(db_path: Path) -> list[dict]:
    async with open_db(db_path) as db:
        cursor = await db.execute(
            """
            SELECT id, name, is_default
            FROM categories
            WHERE is_default = 0
            ORDER BY name COLLATE NOCASE ASC
            """
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def get_category_by_id(db_path: Path, category_id: int) -> dict | None:
    async with open_db(db_path) as db:
        cursor = await db.execute(
            "SELECT id, name, is_default FROM categories WHERE id = ?",
            (category_id,),
        )
        row = await cursor.fetchone()
        return None if row is None else dict(row)


async def create_category(db_path: Path, name: str) -> tuple[bool, str | None]:
    try:
        async with open_db(db_path) as db:
            await db.execute(
                "INSERT INTO categories(name, created_at) VALUES(?, ?)",
                (name, utc_now_iso()),
            )
            await db.commit()
        return True, None
    except IntegrityError:
        return False, "Категория с таким названием уже существует."


async def delete_category_and_reassign(db_path: Path, category_id: int) -> tuple[str, str | None]:
    async with open_db(db_path) as db:
        await db.execute("BEGIN IMMEDIATE")
        cursor = await db.execute(
            "SELECT id, name, is_default FROM categories WHERE id = ?",
            (category_id,),
        )
        category = await cursor.fetchone()
        if category is None:
            await db.rollback()
            return "not_found", None
        if category["is_default"]:
            await db.rollback()
            return "default_forbidden", category["name"]

        cursor = await db.execute(
            "SELECT id FROM categories WHERE is_default = 1 LIMIT 1"
        )
        default_category = await cursor.fetchone()
        if default_category is None:
            await db.rollback()
            return "no_default", None

        await db.execute(
            "UPDATE expenses SET category_id = ? WHERE category_id = ?",
            (default_category["id"], category_id),
        )
        await db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        await db.commit()
        return "deleted", category["name"]

