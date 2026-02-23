from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.constants import (
    CALLBACK_DELETE_CATEGORY,
    CALLBACK_DELETE_CATEGORY_CANCEL,
    CALLBACK_DELETE_EXPENSE,
    CALLBACK_DELETE_EXPENSE_CANCEL,
    CALLBACK_EXPENSE_CATEGORY_CANCEL,
    CALLBACK_EXPENSE_CATEGORY,
    CALLBACK_PICK_MONTH_CANCEL,
    CALLBACK_PICK_MONTH,
    CALLBACK_REPORT_CATEGORY_CANCEL,
    CALLBACK_REPORT_CATEGORY,
    MAIN_MENU_BUTTONS,
    MENU_CANCEL,
)


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    keyboard = [[KeyboardButton(text=button)] for button in MAIN_MENU_BUTTONS]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=MENU_CANCEL)]],
        resize_keyboard=True,
    )


def expense_categories_keyboard(categories: list[dict], amount_minor: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(
            text=category["name"],
            callback_data=f"{CALLBACK_EXPENSE_CATEGORY}:{category['id']}:{amount_minor}",
        )
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data=CALLBACK_EXPENSE_CATEGORY_CANCEL)
    )
    return builder.as_markup()


def delete_categories_keyboard(categories: list[dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(
            text=category["name"],
            callback_data=f"{CALLBACK_DELETE_CATEGORY}:{category['id']}",
        )
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data=CALLBACK_DELETE_CATEGORY_CANCEL)
    )
    return builder.as_markup()


def delete_expenses_keyboard(expenses: list[dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for expense in expenses:
        builder.button(
            text=expense["button_label"],
            callback_data=f"{CALLBACK_DELETE_EXPENSE}:{expense['id']}",
        )
    builder.button(text="❌ Отмена", callback_data=CALLBACK_DELETE_EXPENSE_CANCEL)
    builder.adjust(1)
    return builder.as_markup()


def months_keyboard(months: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for ym, label in months:
        builder.button(text=label, callback_data=f"{CALLBACK_PICK_MONTH}:{ym}")
    builder.adjust(1)
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data=CALLBACK_PICK_MONTH_CANCEL))
    return builder.as_markup()


def report_categories_keyboard(categories: list[dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(
            text=category["name"],
            callback_data=f"{CALLBACK_REPORT_CATEGORY}:{category['id']}",
        )
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data=CALLBACK_REPORT_CATEGORY_CANCEL)
    )
    return builder.as_markup()
