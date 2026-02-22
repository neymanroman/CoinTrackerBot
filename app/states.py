from aiogram.fsm.state import State, StatesGroup


class CategoryStates(StatesGroup):
    waiting_name = State()

