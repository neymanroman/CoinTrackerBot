from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery, Message

from app.constants import (
    CALLBACK_DELETE_EXPENSE,
    CALLBACK_DELETE_EXPENSE_CANCEL,
    CALLBACK_EXPENSE_CATEGORY_CANCEL,
    CALLBACK_EXPENSE_CATEGORY,
    MENU_DELETE_EXPENSES,
)
from app.formatting import format_amount
from app.handlers.common import ensure_user_db
from app.keyboards import delete_expenses_keyboard, expense_categories_keyboard
from app.parsing import parse_amount_minor
from app.repositories.categories_repo import get_category_by_id, list_categories
from app.repositories.expenses_repo import add_expense, delete_expense, list_expenses_in_period
from app.runtime import get_runtime
from app.time_utils import current_year_month, month_bounds_utc, utc_now_iso

router = Router()


@router.message(StateFilter(None), F.text.regexp(r"^\s*\d+(?:[.,]\d{1,2})?\s*$"))
async def amount_input(message: Message) -> None:
    if message.from_user is None or message.text is None:
        return

    amount_minor = parse_amount_minor(message.text)
    if amount_minor is None:
        await message.answer("Не удалось распознать сумму. Пример: 10 или 10,50")
        return

    db_path = await ensure_user_db(message.from_user.id)
    categories = await list_categories(db_path)
    if not categories:
        await message.answer("Сначала добавьте хотя бы одну категорию.")
        return

    await message.answer(
        f"Сумма: {format_amount(amount_minor)}\nВыберите категорию:",
        reply_markup=expense_categories_keyboard(categories, amount_minor),
    )


@router.callback_query(F.data.startswith(f"{CALLBACK_EXPENSE_CATEGORY}:"))
async def amount_category_selected(callback: CallbackQuery) -> None:
    if callback.from_user is None or callback.data is None:
        return

    parts = callback.data.split(":")
    if len(parts) != 3:
        await callback.answer("Некорректные данные.", show_alert=True)
        return

    try:
        category_id = int(parts[1])
        amount_minor = int(parts[2])
    except ValueError:
        await callback.answer("Некорректные данные.", show_alert=True)
        return

    if amount_minor <= 0:
        await callback.answer("Некорректная сумма.", show_alert=True)
        return

    db_path = await ensure_user_db(callback.from_user.id)
    category = await get_category_by_id(db_path, category_id)
    if category is None:
        await callback.answer("Категория не найдена.", show_alert=True)
        return

    await add_expense(
        db_path=db_path,
        category_id=category_id,
        amount_minor=amount_minor,
        spent_at=utc_now_iso(),
    )
    await callback.answer("Трата сохранена.")
    if callback.message is not None:
        await callback.message.edit_text(
            f"Сохранено: {format_amount(amount_minor)}\n"
            f"Категория: {category['name']}"
        )


@router.callback_query(F.data == CALLBACK_EXPENSE_CATEGORY_CANCEL)
async def amount_category_cancel(callback: CallbackQuery) -> None:
    await callback.answer("Добавление траты отменено.")
    if callback.message is not None:
        await callback.message.edit_text("Добавление траты отменено.")


def _parse_expense_spent_at_local(spent_at: str, tz_name: str) -> datetime:
    value = datetime.fromisoformat(spent_at)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(ZoneInfo(tz_name))


def _build_expense_button_label(expense: dict, tz_name: str) -> str:
    spent_local = _parse_expense_spent_at_local(expense["spent_at"], tz_name)
    category = expense["category_name"]
    if len(category) > 20:
        category = f"{category[:17]}..."
    label = f"{spent_local:%d.%m %H:%M} · {format_amount(expense['amount_minor'])} · {category}"
    if len(label) > 64:
        return label[:61] + "..."
    return label


def _format_expenses_delete_list(expenses: list[dict], tz_name: str) -> str:
    lines = ["Траты за текущий месяц:", ""]
    for index, expense in enumerate(expenses, start=1):
        spent_local = _parse_expense_spent_at_local(expense["spent_at"], tz_name)
        lines.append(
            f"{index}. {spent_local:%d.%m %H:%M} - "
            f"{format_amount(expense['amount_minor'])} - {expense['category_name']}"
        )
    return "\n".join(lines)


def _prepare_expenses_for_keyboard(expenses: list[dict], tz_name: str) -> list[dict]:
    result: list[dict] = []
    for expense in expenses:
        result.append(
            {
                "id": expense["id"],
                "button_label": _build_expense_button_label(expense, tz_name),
            }
        )
    return result


async def _load_current_month_expenses(telegram_user_id: int, tz_name: str) -> list[dict]:
    db_path = await ensure_user_db(telegram_user_id)
    year, month = current_year_month(tz_name)
    start_utc, end_utc = month_bounds_utc(year, month, tz_name)
    return await list_expenses_in_period(db_path, start_utc, end_utc)


@router.message(StateFilter(None), F.text == MENU_DELETE_EXPENSES)
async def delete_expenses_prompt(message: Message) -> None:
    if message.from_user is None:
        return

    runtime = get_runtime()
    expenses = await _load_current_month_expenses(
        telegram_user_id=message.from_user.id,
        tz_name=runtime.config.timezone,
    )
    if not expenses:
        await message.answer("В текущем месяце трат нет.")
        return

    await message.answer(
        _format_expenses_delete_list(expenses, runtime.config.timezone),
        reply_markup=delete_expenses_keyboard(
            _prepare_expenses_for_keyboard(expenses, runtime.config.timezone)
        ),
    )


@router.callback_query(F.data.startswith(f"{CALLBACK_DELETE_EXPENSE}:"))
async def delete_expense_execute(callback: CallbackQuery) -> None:
    if callback.from_user is None or callback.data is None:
        return

    try:
        expense_id = int(callback.data.split(":", maxsplit=1)[1])
    except (IndexError, ValueError):
        await callback.answer("Некорректные данные.", show_alert=True)
        return

    db_path = await ensure_user_db(callback.from_user.id)
    deleted = await delete_expense(db_path, expense_id)
    if not deleted:
        await callback.answer("Трата не найдена.", show_alert=True)
        return

    runtime = get_runtime()
    expenses = await _load_current_month_expenses(
        telegram_user_id=callback.from_user.id,
        tz_name=runtime.config.timezone,
    )
    await callback.answer("Трата удалена.")
    if callback.message is None:
        return

    if not expenses:
        await callback.message.edit_text("Трата удалена.\nВ текущем месяце больше нет трат.")
        return

    await callback.message.edit_text(
        _format_expenses_delete_list(expenses, runtime.config.timezone),
        reply_markup=delete_expenses_keyboard(
            _prepare_expenses_for_keyboard(expenses, runtime.config.timezone)
        ),
    )


@router.callback_query(F.data == CALLBACK_DELETE_EXPENSE_CANCEL)
async def delete_expense_cancel(callback: CallbackQuery) -> None:
    await callback.answer("Удаление трат отменено.")
    if callback.message is not None:
        await callback.message.edit_text("Удаление трат отменено.")
