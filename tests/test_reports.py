from pathlib import Path

import pytest

from app.repositories.categories_repo import create_category, list_categories
from app.repositories.expenses_repo import add_expense
from app.repositories.reports_repo import category_year_report, monthly_report
from app.time_utils import month_bounds_utc
from app.user_db import init_user_db


@pytest.mark.asyncio
async def test_monthly_report_returns_total_and_breakdown(tmp_path: Path) -> None:
    db_path = tmp_path / "u3.db"
    await init_user_db(db_path)
    await create_category(db_path, "Еда")
    await create_category(db_path, "Транспорт")

    categories = await list_categories(db_path)
    category_by_name = {item["name"]: item for item in categories}

    await add_expense(
        db_path=db_path,
        category_id=category_by_name["Еда"]["id"],
        amount_minor=1200,
        spent_at="2026-02-10T10:00:00+00:00",
    )
    await add_expense(
        db_path=db_path,
        category_id=category_by_name["Транспорт"]["id"],
        amount_minor=300,
        spent_at="2026-02-11T10:00:00+00:00",
    )
    await add_expense(
        db_path=db_path,
        category_id=category_by_name["Еда"]["id"],
        amount_minor=999,
        spent_at="2026-01-11T10:00:00+00:00",
    )

    start_utc, end_utc = month_bounds_utc(2026, 2, "Europe/Moscow")
    total, rows = await monthly_report(db_path, start_utc, end_utc)

    assert total == 1500
    assert len(rows) == 2
    assert rows[0]["category_name"] in {"Еда", "Транспорт"}


@pytest.mark.asyncio
async def test_category_year_report_has_12_months(tmp_path: Path) -> None:
    db_path = tmp_path / "u4.db"
    await init_user_db(db_path)
    await create_category(db_path, "Здоровье")
    categories = await list_categories(db_path)
    health_id = next(item for item in categories if item["name"] == "Здоровье")["id"]

    await add_expense(
        db_path=db_path,
        category_id=health_id,
        amount_minor=500,
        spent_at="2026-01-05T08:00:00+00:00",
    )
    await add_expense(
        db_path=db_path,
        category_id=health_id,
        amount_minor=700,
        spent_at="2026-03-15T08:00:00+00:00",
    )
    await add_expense(
        db_path=db_path,
        category_id=health_id,
        amount_minor=900,
        spent_at="2025-12-20T08:00:00+00:00",
    )

    category_name, total, monthly = await category_year_report(
        db_path=db_path,
        category_id=health_id,
        year=2026,
        tz_name="Europe/Moscow",
    )

    assert category_name == "Здоровье"
    assert total == 1200
    assert len(monthly) == 12
    assert monthly[0] == 500
    assert monthly[2] == 700
    assert sum(monthly) == 1200
