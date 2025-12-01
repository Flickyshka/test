import asyncio
import logging
import os
import sqlite3
from lib2to3.fixes.fix_input import context
from sysconfig import get_path
from xml.etree.ElementTree import tostring
from aiogram import html
from Tools.scripts.pindent import delete_file
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import Command
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import FSInputFile, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import Keyboards as kb
import States as st
import config as cfg
import database as data
import filter
import register as reg

logging.basicConfig(level=logging.INFO)
# Объект бота
bot = Bot(token=cfg.token, default = DefaultBotProperties(parse_mode=ParseMode.HTML))

# Диспетчер
dp = Dispatcher()
dp.include_router(reg.router)

# БД
from database import db,cursor

@dp.message(Command("start"))
async def cmd_start(message: types.Message,  state: FSMContext):
    user_channel_status = await bot.get_chat_member(chat_id='@ratemyproject', user_id=message.from_user.id)
    if user_channel_status.status != 'left':
        await message.answer(f'''Привет! 👋 {html.bold(html.quote(message.from_user.full_name))} 
    
Я — бот <b>«Rate My Project»!</b> 🎶 
Здесь ты можешь открывать новых исполнителей для себя и делиться своим мнением о их музыке. 
Оцени треки от 1 до 10, и помоги артистам стать лучше!

Готов оценивать? Давай начнем! ✨''')

        cursor.execute('SELECT id FROM Users WHERE id = ?', (message.from_user.id,))
        if not cursor.fetchall():
            await message.answer('Вижу вы впервые воспользовались ботом, вам нужно пройти регистрацию.')
            return await reg.register(message,state)
        else:
            return await menu(message)
    else:
        await message.answer('Для начала работы бота подпишитесь на наш канал.\nt.me/ratemyproject', reply_markup=kb.SubKb())
        await state.set_state(st.Registration.unsubed)

@dp.message(F.text.lower() == 'проверить')
async def checkSub(message: types.Message,  state: FSMContext):
    user_channel_status = await bot.get_chat_member(chat_id='@ratemyproject', user_id=message.from_user.id)
    if user_channel_status.status != 'left':
        await message.answer('Спасибо за подписку!')
        await state.set_state(st.Registration.subed)
        return await cmd_start(message,state)
    else:
        await message.answer('Вы не подписаны.\nt.me/ratemyproject', reply_markup=kb.SubKb())

@dp.message(Command('rules'))
async def cmd_rules(message: types.Message):
    await message.answer('''Правила
Без хуйни 
Без обложен с сиськами и писька и вентиляторами и цп и тд  
Без рекламы сторонней хуйни в обложке треке и инфо
Нельзя кидать не свои треки''')

@dp.message(Command('menu'),filter.RegisteredUsr())
async def menu(message: types.message):
    await message.answer('Главное меню:',reply_markup=kb.MenuKb())

@dp.message(F.text.lower() == '😶‍🌫️ ваш профиль',filter.RegisteredUsr())
async def profile(message: types.Message, state: FSMContext):
    await state.set_state(st.Profile.ProfileMenu)

    cursor.execute('SELECT name, type, desc FROM Users WHERE id = ?', (message.from_user.id,))
    for k in cursor.fetchall():
        name = k[0]
        if k[1] == 'art':
            profiletype='Артист'
        else:
            profiletype = 'Слушатель'
        desc = k[2]
    print(name,profiletype)
    if profiletype=='Артист':
        try:
            await message.answer_photo(FSInputFile(f'Avatars/{message.from_user.id}'),caption = f'''
Отображаемое имя: {html.bold(html.quote(name))}
Тип профиля: {html.bold(html.quote(profiletype))}
Средняя оценка треков: <b>14.88</b> ⭐

{desc}
    ''',reply_markup=kb.ProfileKb(message))
        except:
            await message.answer(f'''
Отображаемое имя: {html.bold(html.quote(name))}
Тип профиля: {html.bold(html.quote(profiletype))}
Средняя оценка треков: <b>14.88</b> ⭐

{desc}
    ''',reply_markup=kb.ProfileKb(message))
    else:
        try:
            await message.answer_photo(FSInputFile(f'Avatars/{message.from_user.id}'), caption=f'''
Отображаемое имя: {html.bold(html.quote(name))}
Тип профиля: {html.bold(html.quote(profiletype))}
        ''', reply_markup=kb.ProfileKb(message))
        except:
            await message.answer(f'''
Отображаемое имя: {html.bold(html.quote(name))}
Тип профиля: {html.bold(html.quote(profiletype))}
        ''', reply_markup=kb.ProfileKb(message))

@dp.message(F.text.lower() == '🖼️ изменить фото',filter.RegisteredUsr())
async def get_photo(message: types.Message, state: FSMContext):
    await state.set_state(st.Profile.WaitingForPhoto)
    await message.answer('Отправьте фотографию:',reply_markup=kb.SetPhotoButton())

@dp.message(st.Profile.WaitingForPhoto, F.photo)
async def get_photo_process(message: types.Message, state: FSMContext):
    name = str(message.from_user.id)
    await message.bot.download(message.photo[-1].file_id, 'Avatars/' + name)
    await message.answer('Заебок, скачано!',reply_markup=kb.ProfileKb(message))
    return await profile(message,state)

@dp.message(st.Profile.WaitingForPhoto, F.text.lower() == '❌ удалить фото',filter.RegisteredUsr())
async def get_photo_delete(message: types.Message, state: FSMContext):
    name = str(message.from_user.id)
    os.remove('Avatars/' + name)
    await message.answer('Заебок, удалено!',reply_markup=kb.ProfileKb(message))
    return await profile(message,state)

@dp.message(F.text.lower() == '😶‍🌫️ изменить ник',filter.RegisteredUsr())
async def get_displayName(message: types.Message, state: FSMContext):
    await state.set_state(st.Profile.WaitingForDisplayName)
    await message.answer('Введите новое отображаемое имя:',reply_markup=kb.BackButton())

@dp.message(st.Profile.WaitingForDisplayName, F.text, F.text.lower() != '↩️ назад',filter.RegisteredUsr())
async def get_displayName_process(message: types.Message, state: FSMContext):
    if len(message.text) <= 32:
        cursor.execute('UPDATE Users SET name = ? WHERE id = ?', (message.text, message.from_user.id))
        db.commit()
        await message.answer('Отображаемое имя успешно изменено!')
        return await profile(message, state)
    else:
        await message.answer('Длина имени не может быть больше 32-ух символов.')

@dp.message(F.text.lower() == '📄 изменить описание',filter.RegisteredUsr())
async def get_desc(message: types.Message, state: FSMContext):
    await state.set_state(st.Profile.WaitingForDesc)
    await message.answer('Напишите новое описание для профиля:',reply_markup=kb.BackButton())

@dp.message(st.Profile.WaitingForDesc, F.text, F.text.lower() != '↩️ назад',filter.RegisteredUsr())
async def get_desc_process(message: types.Message, state: FSMContext):
    if len(message.text) <= 150:
        cursor.execute('UPDATE Users SET desc = ? WHERE id = ?', (message.text, message.from_user.id))
        db.commit()
        await message.answer('Описание профиля успешно изменено!')
        return await profile(message, state)
    else:
        await message.answer('Описание профиля не может быть длинее 150-ти символов.')

@dp.message(F.text.lower() == '❓ faq',filter.RegisteredUsr())
async def faq(message: types.Message):
    await message.reply('''FAQ

1. Что такое «Rate My Project»?
«Rate My Project» — это бот, созданный Шрековом и Фликушкой, который позволяет оценивать музыку исполнителей. Ты можешь слушать треки и выставлять им оценки от 1 до 10!

2. Как работает бот?
После того как ты запустишь бота, он предложит тебе зарегистрироваться  и начать прослушивать треки. После прослушивания ты сможешь выставить оценку и оставить отзыв, если захочешь.

3. Как я могу отправить свой трек для оценки?
Ты можешь отправить свой трек в специальном разделе бота. Убедись, что он соответствует нашим требованиям по качеству и формату.

4. Как долго будут доступны треки для оценки?
Треки будут доступны для оценки до тех пор, пока не будут собраны достаточное количество отзывов. Период оценки может варьироваться в зависимости от активности пользователей.

5. Как я увижу свои оценки и отзывы?
После оценки каждого трека ты сможешь просмотреть свои оценки в разделе «Мои оценки». Ты также получишь сводный отчет о всех треках, которые оценил.

6. Могу ли я оставить комментарии к трекам?
Да! Мы приветствуем конструктивные отзывы и комментарии. Это поможет исполнителям улучшать свои навыки и творчество.

7. Как я могу поддержать любимых исполнителей?
Оставляй высокие оценки и положительные отзывы! Также делись их музыкой с друзьями и знакомыми — это поможет им развиваться.

8. Что делать, если у меня возникли проблемы с ботом?
Если у тебя возникли вопросы или проблемы, не стесняйся обратиться в поддержку, написав в чат с администрацией бота. Мы поможем тебе разобраться!

9. Как часто добавляются новые треки?
Новые треки добавляются регулярно. Следи за обновлениями в боте, чтобы не пропустить интересные работы!

10. Можно ли оценивать треки нескольких жанров?
Да, мы принимаем треки разных жанров! Чем более разнообразной будет твоя оценка, тем интереснее будет опыт для всех участников. 

Если у тебя есть другие вопросы или предложения, не стесняйся задавать их! 🎶✨''')

@dp.message(F.text.lower() == '⭐ оценивать',filter.RegisteredUsr())
async def rate(message: types.Message):
    await message.answer('''Оценивай братан!!
    ''',reply_markup=kb.RateInlineKb())
    await  message.answer('Твоя оценка:',reply_markup=kb.RateKb())


@dp.message(F.text.lower() == '↩️ назад',filter.RegisteredUsr())
async def Cancel(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    print(current_state)
    if current_state is None:
        return await menu(message)

    if current_state == st.Profile.ProfileMenu:
        await state.clear()
        return await menu(message)

    if current_state == st.Profile.WaitingForPhoto or st.Profile.WaitingForDisplayName or st.Profile.WaitingForDesc:
        await state.set_state(st.Profile.ProfileMenu)
        return await profile(message,state)

    print(current_state)


# Запуск процесса поллинга новых апдейтов
async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())