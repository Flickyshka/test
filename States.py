from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup


class Profile(StatesGroup):
    ProfileMenu = State()
    WaitingForPhoto = State()
    WaitingForDisplayName = State()
    WaitingForDesc = State()

class Registration(StatesGroup):
    unsubed = State()
    subed = State()
    name = State()
    type = State()
    desc = State()
    photo = State()