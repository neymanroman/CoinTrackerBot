from __future__ import annotations

from pathlib import Path

from app.db import open_db
from app.time_utils import utc_now_iso


async def add_expense(
    db_path: Path,
    category_id: int,
    amount_minor: int,
    spent_at: str,
) -> None:
    async with open_db(db_path) as db:
        await db.execute(
            """
            INSERT INTO expenses(category_id, amount_minor, spent_at, created_at)
            VALUES(?, ?, ?, ?)
            """,
            (category_id, amount_minor, spent_at, utc_now_iso()),
        )
        await db.commit()


async def list_expenses_in_period(
    db_path: Path,
    start_utc: str,
    end_utc: str,
) -> list[dict]:
    async with open_db(db_path) as db:
        cursor = await db.execute(
            """
            SELECT e.id, e.amount_minor, e.spent_at, c.name AS category_name
            FROM expenses e
            JOIN categories c ON c.id = e.category_id
            WHERE e.spent_at >= ? AND e.spent_at < ?
            ORDER BY e.spent_at DESC, e.id DESC
            """,
            (start_utc, end_utc),
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def delete_expense(db_path: Path, expense_id: int) -> bool:
    async with open_db(db_path) as db:
        cursor = await db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        await db.commit()
        return cursor.rowcount > 0
