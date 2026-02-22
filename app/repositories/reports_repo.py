from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from app.db import open_db
from app.time_utils import year_bounds_utc


async def monthly_report(
    db_path: Path,
    start_utc: str,
    end_utc: str,
) -> tuple[int, list[dict]]:
    async with open_db(db_path) as db:
        cursor = await db.execute(
            """
            SELECT COALESCE(SUM(amount_minor), 0) AS total
            FROM expenses
            WHERE spent_at >= ? AND spent_at < ?
            """,
            (start_utc, end_utc),
        )
        total_row = await cursor.fetchone()
        total = int(total_row["total"]) if total_row else 0

        cursor = await db.execute(
            """
            SELECT c.name AS category_name, SUM(e.amount_minor) AS total_minor
            FROM expenses e
            JOIN categories c ON c.id = e.category_id
            WHERE e.spent_at >= ? AND e.spent_at < ?
            GROUP BY c.id, c.name
            ORDER BY total_minor DESC, c.name COLLATE NOCASE ASC
            """,
            (start_utc, end_utc),
        )
        rows = await cursor.fetchall()
        return total, [dict(row) for row in rows]


async def category_year_report(
    db_path: Path,
    category_id: int,
    year: int,
    tz_name: str,
) -> tuple[str | None, int, list[int]]:
    async with open_db(db_path) as db:
        cursor = await db.execute(
            "SELECT name FROM categories WHERE id = ?",
            (category_id,),
        )
        category_row = await cursor.fetchone()
        if category_row is None:
            return None, 0, [0] * 12

        start_utc, end_utc = year_bounds_utc(year, tz_name)
        cursor = await db.execute(
            """
            SELECT amount_minor, spent_at
            FROM expenses
            WHERE category_id = ? AND spent_at >= ? AND spent_at < ?
            ORDER BY spent_at ASC
            """,
            (category_id, start_utc, end_utc),
        )
        rows = await cursor.fetchall()

    tz = ZoneInfo(tz_name)
    monthly = [0] * 12
    total = 0
    for row in rows:
        amount = int(row["amount_minor"])
        spent_at_utc = datetime.fromisoformat(row["spent_at"])
        if spent_at_utc.tzinfo is None:
            spent_at_utc = spent_at_utc.replace(tzinfo=timezone.utc)
        spent_local = spent_at_utc.astimezone(tz)
        monthly[spent_local.month - 1] += amount
        total += amount

    return str(category_row["name"]), total, monthly
