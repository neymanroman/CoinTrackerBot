from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.constants import (
    CALLBACK_DELETE_CATEGORY,
    CALLBACK_DELETE_CATEGORY_CANCEL,
    MAIN_MENU_BUTTONS,
    MENU_ADD_CATEGORY,
    MENU_CANCEL,
    MENU_DELETE_CATEGORY,
    MENU_LIST_CATEGORIES,
)
from app.formatting import format_categories
from app.handlers.common import ensure_user_db
from app.keyboards import cancel_keyboard, delete_categories_keyboard, main_menu_keyboard
from app.repositories.categories_repo import (
    create_category,
    delete_category_and_reassign,
    list_categories,
    list_deletable_categories,
)
from app.states import CategoryStates

router = Router()


@router.message(F.text == MENU_ADD_CATEGORY)
async def add_category_prompt(message: Message, state: FSMContext) -> None:
    await state.set_state(CategoryStates.waiting_name)
    await message.answer(
        "Введите название новой категории или нажмите «Отмена».",
        reply_markup=cancel_keyboard(),
    )


@router.message(CategoryStates.waiting_name, F.text == MENU_CANCEL)
async def add_category_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Добавление категории отменено.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(CategoryStates.waiting_name, F.text.in_(MAIN_MENU_BUTTONS))
async def add_category_menu_pressed(message: Message) -> None:
    await message.answer(
        "Сейчас вы в режиме добавления категории. "
        "Введите название или нажмите «❌ Отмена».",
        reply_markup=cancel_keyboard(),
    )


@router.message(CategoryStates.waiting_name, F.text)
async def add_category_save(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    name = message.text.strip()
    if len(name) < 1 or len(name) > 40:
        await message.answer(
            "Название должно быть длиной от 1 до 40 символов.",
            reply_markup=cancel_keyboard(),
        )
        return

    db_path = await ensure_user_db(message.from_user.id)
    success, error = await create_category(db_path, name)
    if not success:
        await message.answer(
            error or "Не удалось добавить категорию.",
            reply_markup=cancel_keyboard(),
        )
        return

    await state.clear()
    await message.answer(
        f"Категория «{name}» добавлена.",
        reply_markup=main_menu_keyboard(),
    )


@router.message(F.text == MENU_LIST_CATEGORIES)
async def categories_list(message: Message) -> None:
    if message.from_user is None:
        return
    db_path = await ensure_user_db(message.from_user.id)
    categories = await list_categories(db_path)
    await message.answer(format_categories(categories))


@router.message(F.text == MENU_DELETE_CATEGORY)
async def delete_category_prompt(message: Message) -> None:
    if message.from_user is None:
        return
    db_path = await ensure_user_db(message.from_user.id)
    categories = await list_deletable_categories(db_path)
    if not categories:
        await message.answer("Удалять нечего: есть только категория по умолчанию.")
        return
    await message.answer(
        "Выберите категорию для удаления:",
        reply_markup=delete_categories_keyboard(categories),
    )


@router.callback_query(F.data.startswith(f"{CALLBACK_DELETE_CATEGORY}:"))
async def delete_category_execute(callback: CallbackQuery) -> None:
    if callback.from_user is None or callback.data is None:
        return

    try:
        category_id = int(callback.data.split(":", maxsplit=1)[1])
    except (IndexError, ValueError):
        await callback.answer("Некорректные данные.", show_alert=True)
        return

    db_path = await ensure_user_db(callback.from_user.id)
    status, name = await delete_category_and_reassign(db_path, category_id)
    if status == "not_found":
        await callback.answer("Категория не найдена.", show_alert=True)
        return
    if status == "default_forbidden":
        await callback.answer("Эту категорию удалить нельзя.", show_alert=True)
        return
    if status == "no_default":
        await callback.answer("Не найдена категория по умолчанию.", show_alert=True)
        return

    await callback.answer("Категория удалена.")
    if callback.message is not None:
        await callback.message.edit_text(
            f"Категория «{name}» удалена.\n"
            "Все связанные траты перенесены в «Без категории»."
        )


@router.callback_query(F.data == CALLBACK_DELETE_CATEGORY_CANCEL)
async def delete_category_cancel(callback: CallbackQuery) -> None:
    await callback.answer("Удаление категории отменено.")
    if callback.message is not None:
        await callback.message.edit_text("Удаление категории отменено.")
