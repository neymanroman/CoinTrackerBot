from __future__ import annotations

from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from app.constants import (
    CALLBACK_PICK_MONTH,
    CALLBACK_PICK_MONTH_CANCEL,
    CALLBACK_REPORT_CATEGORY,
    CALLBACK_REPORT_CATEGORY_CANCEL,
    MENU_REPORT_BY_CATEGORY,
    MENU_REPORT_CURRENT_MONTH,
    MENU_REPORT_SELECTED_MONTH,
)
from app.formatting import format_category_year_report, format_monthly_report
from app.handlers.common import ensure_user_db
from app.keyboards import months_keyboard, report_categories_keyboard
from app.repositories.categories_repo import list_categories
from app.repositories.reports_repo import category_year_report, monthly_report
from app.time_utils import (
    current_year_month,
    month_bounds_utc,
    month_label,
    months_current_year_to_date,
    parse_ym,
)
from app.runtime import get_runtime

router = Router()


async def _send_month_report(message: Message, telegram_user_id: int, year: int, month: int) -> None:
    runtime = get_runtime()
    db_path = await ensure_user_db(telegram_user_id)
    start_utc, end_utc = month_bounds_utc(year, month, runtime.config.timezone)
    total, rows = await monthly_report(db_path, start_utc, end_utc)
    title = f"Траты за {month_label(year, month)}"
    await message.answer(format_monthly_report(title, total, rows))


@router.message(F.text == MENU_REPORT_CURRENT_MONTH)
async def report_current_month(message: Message) -> None:
    if message.from_user is None:
        return
    runtime = get_runtime()
    year, month = current_year_month(runtime.config.timezone)
    await _send_month_report(message, message.from_user.id, year, month)


@router.message(F.text == MENU_REPORT_SELECTED_MONTH)
async def report_selected_month_prompt(message: Message) -> None:
    runtime = get_runtime()
    months = months_current_year_to_date(runtime.config.timezone)
    await message.answer("Выберите месяц:", reply_markup=months_keyboard(months))


@router.callback_query(F.data.startswith(f"{CALLBACK_PICK_MONTH}:"))
async def report_selected_month_execute(callback: CallbackQuery) -> None:
    if callback.data is None:
        return

    runtime = get_runtime()
    ym = callback.data.split(":", maxsplit=1)[1]
    if ym not in {month for month, _ in months_current_year_to_date(runtime.config.timezone)}:
        await callback.answer("Месяц недоступен для выбора.", show_alert=True)
        return

    parsed = parse_ym(ym)
    if parsed is None:
        await callback.answer("Некорректный месяц.", show_alert=True)
        return
    year, month = parsed
    await callback.answer()
    if callback.message is not None and callback.from_user is not None:
        await _send_month_report(callback.message, callback.from_user.id, year, month)


@router.callback_query(F.data == CALLBACK_PICK_MONTH_CANCEL)
async def report_selected_month_cancel(callback: CallbackQuery) -> None:
    await callback.answer("Выбор месяца отменен.")
    if callback.message is not None:
        await callback.message.edit_text("Выбор месяца отменен.")


@router.message(F.text == MENU_REPORT_BY_CATEGORY)
async def report_by_category_prompt(message: Message) -> None:
    if message.from_user is None:
        return
    db_path = await ensure_user_db(message.from_user.id)
    categories = await list_categories(db_path)
    if not categories:
        await message.answer("Категорий пока нет.")
        return
    await message.answer(
        "Выберите категорию:",
        reply_markup=report_categories_keyboard(categories),
    )


@router.callback_query(F.data.startswith(f"{CALLBACK_REPORT_CATEGORY}:"))
async def report_by_category_execute(callback: CallbackQuery) -> None:
    if callback.from_user is None or callback.data is None:
        return
    try:
        category_id = int(callback.data.split(":", maxsplit=1)[1])
    except (IndexError, ValueError):
        await callback.answer("Некорректные данные.", show_alert=True)
        return

    runtime = get_runtime()
    year, current_month = current_year_month(runtime.config.timezone)
    db_path = await ensure_user_db(callback.from_user.id)
    category_name, total, monthly = await category_year_report(
        db_path=db_path,
        category_id=category_id,
        year=year,
        tz_name=runtime.config.timezone,
    )
    if category_name is None:
        await callback.answer("Категория не найдена.", show_alert=True)
        return

    await callback.answer()
    if callback.message is not None:
        await callback.message.answer(
            format_category_year_report(
                year=year,
                category_name=category_name,
                total=total,
                monthly=monthly,
                through_month=current_month,
            )
        )


@router.callback_query(F.data == CALLBACK_REPORT_CATEGORY_CANCEL)
async def report_by_category_cancel(callback: CallbackQuery) -> None:
    await callback.answer("Выбор категории отменен.")
    if callback.message is not None:
        await callback.message.edit_text("Выбор категории отменен.")
