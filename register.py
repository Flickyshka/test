from aiogram import Router, F
from aiogram import types
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from pyexpat.errors import messages

from database import db,cursor

import Keyboards as kb
import States as st

router = Router()

@router.message(st.Registration.subed)
async def register(message: types.Message, state: FSMContext):
    await message.answer('Для начала введите отображаемое имя:')
    await state.set_state(st.Registration.name)

@router.message(st.Registration.name, F.text)
async def get_name(message: types.Message, state: FSMContext):
    if len(message.text) <= 32:
        await state.update_data(displayName=message.text)
        await message.answer(f"Отлично, {message.text}, выберите ваш тип профиля.",reply_markup=kb.GetType())
        await state.set_state(st.Registration.type)
    else:
        await message.answer('Длина имени не может быть больше 32-ух символов.')

@router.message(st.Registration.type,(F.text.lower().contains('артист')) | (F.text.lower().contains('слушатель')))
async def get_type(message: types.Message, state: FSMContext):
    if message.text=='🎧 Артист':
        await state.update_data(profileType='art')
        await message.answer('Замечательно, вижу вы артист, может хотите написать пару слов о себе?')
        await message.answer('Напишите описание для профиля:',reply_markup=kb.SkipButton())
        await state.set_state(st.Registration.desc)
    else:
        await state.update_data(profileType='usr')
        await state.update_data(description='')
        await message.answer('Теперь нужно поставить фотографию для профиля.',reply_markup=kb.SkipButton())
        await message.answer('Отправьте фотографию:')
        await state.set_state(st.Registration.photo)

@router.message(st.Registration.desc, F.text,F.text.lower()!='↪️ пропустить')
async def get_desc(message: types.Message, state: FSMContext):
    if len(message.text) <= 150:
        await state.update_data(description=message.text)
        await message.answer('Теперь нужно поставить фотографию для профиля.')
        await message.answer('Отправьте фотографию:',reply_markup=kb.SkipButton())
        await state.set_state(st.Registration.photo)
    else:
        await message.answer('Описание профиля не может быть длинее 150-ти символов.')

@router.message(st.Registration.photo,F.photo,F.text,F.text.lower()!='↪️ пропустить')
async def get_photo(message: types.Message, state: FSMContext):
    name = str(message.from_user.id)
    await message.bot.download(message.photo[-1].file_id, 'Avatars/' + name)
    user_data = await state.get_data()
    cursor.execute('INSERT INTO Users (id, name, type, desc) VALUES (?, ?, ?, ?)', (f'{message.from_user.id}', f'{user_data["displayName"]}', f'{user_data["profileType"]}', f'{user_data["description"]}'))
    db.commit()
    await message.answer('Фото установлено! Регистрация завершена.',reply_markup=kb.MenuKb())
    await state.clear()

@router.message(F.text.lower()=='↪️ пропустить')
async def skip(message: types.Message, state: FSMContext):
    sat = await state.get_state()
    if sat == st.Registration.desc:
        await state.update_data(description='')
        await state.set_state(st.Registration.photo)
        return await get_photo()

    if sat == st.Registration.photo:
        user_data = await state.get_data()
        cursor.execute('INSERT INTO Users (id, name, type, desc) VALUES (?, ?, ?, ?)', (
        f'{message.from_user.id}', f'{user_data["displayName"]}', f'{user_data["profileType"]}',
        f'{user_data["description"]}'))
        db.commit()
        await message.answer('Регистрация завершена.', reply_markup=kb.MenuKb())
        await state.clear()