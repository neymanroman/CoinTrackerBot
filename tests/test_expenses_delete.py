from pathlib import Path

import pytest

from app.repositories.categories_repo import create_category, list_categories
from app.repositories.expenses_repo import add_expense, delete_expense, list_expenses_in_period
from app.time_utils import month_bounds_utc
from app.user_db import init_user_db


@pytest.mark.asyncio
async def test_list_and_delete_expenses_in_period(tmp_path: Path) -> None:
    db_path = tmp_path / "u_delete_expenses.db"
    await init_user_db(db_path)

    created, _ = await create_category(db_path, "Еда")
    assert created
    categories = await list_categories(db_path)
    food_id = next(item for item in categories if item["name"] == "Еда")["id"]

    await add_expense(
        db_path=db_path,
        category_id=food_id,
        amount_minor=1200,
        spent_at="2026-02-10T10:00:00+00:00",
    )
    await add_expense(
        db_path=db_path,
        category_id=food_id,
        amount_minor=700,
        spent_at="2026-01-10T10:00:00+00:00",
    )

    start_utc, end_utc = month_bounds_utc(2026, 2, "Europe/Moscow")
    expenses = await list_expenses_in_period(db_path, start_utc, end_utc)
    assert len(expenses) == 1
    assert expenses[0]["amount_minor"] == 1200

    deleted = await delete_expense(db_path, expenses[0]["id"])
    assert deleted is True

    expenses_after_delete = await list_expenses_in_period(db_path, start_utc, end_utc)
    assert expenses_after_delete == []

    deleted_again = await delete_expense(db_path, expenses[0]["id"])
    assert deleted_again is False

