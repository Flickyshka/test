from aiogram.types import Message

from aiogram import types
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup

from database import cursor


def MenuKb():
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text='⭐ Оценивать'))
    builder.row(
        types.KeyboardButton(text='😶‍🌫️ Ваш профиль'),
        types.KeyboardButton(text='🔥 Топ')
    )
    builder.row(types.KeyboardButton(text='❓ FaQ'))
    return builder.as_markup(resize_keyboard=True)

def RateKb():
    builder = ReplyKeyboardBuilder()
    for i in range (1,11):
        builder.add(types.KeyboardButton(text=f'{str(i)}'))
    builder.adjust(5)
    builder.row(types.KeyboardButton(text='↩️ Назад'),
                types.KeyboardButton(text='✉️ Сообщение'),
                types.KeyboardButton(text='⚠️ Репорт')
                )
    return builder.as_markup(resize_keyboard=True)

def ProfileKb(message: Message):
    cursor.execute('SELECT name, type, desc FROM Users WHERE id = ?', (message.from_user.id,))
    for k in cursor.fetchall():
        if k[1] == 'art':
            profiletype = 'art'
        else:
            profiletype = 'usr'
    builder = ReplyKeyboardBuilder()
    if profiletype == 'art':
        builder.row(
            types.KeyboardButton(text='🖼️ Изменить фото'),
            types.KeyboardButton(text='📄 Изменить описание'),
            types.KeyboardButton(text='😶‍🌫️ Изменить ник')
        )
        builder.row(
            types.KeyboardButton(text='⬆️ Загрузить трек')
        )
        builder.row(
            types.KeyboardButton(text='↩️ Назад'),
            types.KeyboardButton(text='🎵 Мои треки')
        )
        return builder.as_markup(resize_keyboard=True)
    else:
        builder.row(
            types.KeyboardButton(text='🖼️ Изменить фото'),
            types.KeyboardButton(text='😶‍🌫️ Изменить ник')
        )
        builder.row(
            types.KeyboardButton(text='↩️ Назад'),
        )
        return builder.as_markup(resize_keyboard=True)

def RateInlineKb():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(
        text="Soundcloud", url="https://soundcloud.com/zerodays/acxa6_tamaeb")
    )
    return builder.as_markup()

def SetPhotoButton():
    builder = ReplyKeyboardBuilder()
    builder.row(
        types.KeyboardButton(text='↩️ Назад'),
        types.KeyboardButton(text='❌ Удалить фото')
    )
    return builder.as_markup(resize_keyboard=True)

def GetType():
    builder = ReplyKeyboardBuilder()
    builder.row(
        types.KeyboardButton(text='🎧 Артист'),
        types.KeyboardButton(text='🥶 Слушатель')
    )
    return builder.as_markup(resize_keyboard=True)

def BackButton():
    builder = ReplyKeyboardBuilder()
    builder.row(
        types.KeyboardButton(text='↩️ Назад'),
    )
    return builder.as_markup(resize_keyboard=True)

def SkipButton():
    builder = ReplyKeyboardBuilder()
    builder.row(
        types.KeyboardButton(text='↪️ Пропустить'),
    )
    return builder.as_markup(resize_keyboard=True)

def SubKb():
    builder = ReplyKeyboardBuilder()
    builder.row(
        types.KeyboardButton(text='Проверить'),
    )
    return builder.as_markup(resize_keyboard=True)
