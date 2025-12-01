from aiogram.filters import BaseFilter
from aiogram.types import Message

from database import cursor


class RegisteredUsr(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        cursor.execute('SELECT id FROM Users WHERE id = ?', (message.from_user.id,))
        if not cursor.fetchall():
            return False
        else:
            return True