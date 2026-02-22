from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.handlers.common import ensure_user_db
from app.keyboards import main_menu_keyboard

router = Router()


@router.message(CommandStart())
async def on_start(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return
    await ensure_user_db(message.from_user.id)
    await state.clear()
    await message.answer(
        "Привет! Я CoinTracker.\n"
        "Отправь число, чтобы добавить трату.\n"
        "Команды доступны в меню ниже.",
        reply_markup=main_menu_keyboard(),
    )

