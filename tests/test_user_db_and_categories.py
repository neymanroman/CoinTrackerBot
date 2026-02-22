from datetime import datetime, timezone
from pathlib import Path

import pytest

from app.constants import DEFAULT_CATEGORY_NAME
from app.db import open_db
from app.repositories.categories_repo import (
    create_category,
    delete_category_and_reassign,
    get_category_by_id,
    list_categories,
)
from app.repositories.expenses_repo import add_expense
from app.user_db import init_user_db


@pytest.mark.asyncio
async def test_init_user_db_creates_default_category(tmp_path: Path) -> None:
    db_path = tmp_path / "u1.db"
    await init_user_db(db_path)

    categories = await list_categories(db_path)
    assert len(categories) == 1
    assert categories[0]["name"] == DEFAULT_CATEGORY_NAME
    assert categories[0]["is_default"] == 1


@pytest.mark.asyncio
async def test_delete_category_reassigns_expenses_and_hard_deletes(tmp_path: Path) -> None:
    db_path = tmp_path / "u2.db"
    await init_user_db(db_path)

    success, _ = await create_category(db_path, "Еда")
    assert success

    categories = await list_categories(db_path)
    default_category = next(item for item in categories if item["is_default"] == 1)
    custom_category = next(item for item in categories if item["name"] == "Еда")

    spent_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    await add_expense(
        db_path=db_path,
        category_id=custom_category["id"],
        amount_minor=1500,
        spent_at=spent_at,
    )

    status, _ = await delete_category_and_reassign(db_path, custom_category["id"])
    assert status == "deleted"

    deleted_category = await get_category_by_id(db_path, custom_category["id"])
    assert deleted_category is None

    remaining_categories = await list_categories(db_path)
    assert len(remaining_categories) == 1
    assert remaining_categories[0]["id"] == default_category["id"]

    async with open_db(db_path) as db:
        cursor = await db.execute("SELECT category_id FROM expenses LIMIT 1")
        expense_row = await cursor.fetchone()
    assert expense_row is not None
    assert expense_row["category_id"] == default_category["id"]
