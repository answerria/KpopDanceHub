import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.client.session.aiohttp import AiohttpSession
from databasekpopnya import (
    init_db,
    add_user,
    create_profile_table,
    save_profile,
    get_profile,
    delete_profile,
    get_statistics,
    get_all_users,
    add_privacy_columns,
    get_profile_full,
    toggle_hide_age,
    toggle_visibility_socials,
    add_extra_profile_columns,
    update_profile_field,
    create_events_table,
    add_event,
    get_all_events,
    create_halls_table,
    add_hall,
    get_all_halls,
    get_pending_halls,
    approve_hall,
    reject_hall,
    delete_hall,
    get_hall_by_id,
    add_halls_approval_column,
    create_costumes_table,
    add_costume,
    get_all_costumes,
    get_costumes_by_category,
    get_pending_costumes,
    approve_costume,
    reject_costume,
    delete_costume,
    get_costume_by_id
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

from flask import Flask
from threading import Thread
from waitress import serve

app = Flask('')

@app.route('/')
def home():
    return "OK", 200

def run():
    port = int(os.environ.get("PORT", 8080))
    serve(app, host='0.0.0.0', port=port, threads=4)

def keep_alive():
    t = Thread(target=run, daemon=True)
    t.start()

class ProfileForm(StatesGroup):
    name = State()
    experience = State()
    age = State()


class EditProfileForm(StatesGroup):
    name = State()
    experience = State()
    age = State()
    description = State()
    socials = State()

class DeleteProfileForm(StatesGroup):
        confirm = State()

class HallForm(StatesGroup):
    name = State()
    address = State()
    price = State()
    size = State()
    description = State()
    contact = State()
    photo = State()

class CostumeForm(StatesGroup):
    category = State()
    title = State()
    description = State()
    price = State()
    size = State()
    city = State()
    contact = State()
    photo = State()

class ProjectForm(StatesGroup):
    kind = State()
    title = State()
    role = State()
    description = State()
    video = State()
    contact = State()

async def main():
    print("Запуск бота...")

    await init_db()
    await create_profile_table()
    await add_privacy_columns()
    await add_extra_profile_columns()
    await create_events_table()
    await create_halls_table()
    await add_halls_approval_column()
    await create_costumes_table()
    session = AiohttpSession()
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher()

    
    MENU_BUTTONS = {"👤 Мой профиль", "📅 Афиша", "📰 Кпоп Липецк", "🏢 Аренда залов", "💕 Костюмы и пошив", "🎥 Видеографы", "❄️ Проекты", "📹 Челленджи", "✏️ Редактировать профиль", "📝 Мои объявления", "⚙️ Настройки приватности", "🗑️ Удалить профиль", "⬅️ Назад", "👥 Все пользователи", "📊 Статистика", "🏢 Модерация залов", "💕 Модерация костюмов", "⚙️ Модерация проектов", "✏️ Изменить имя", "💃 Изменить опыт", "🎂 Изменить возраст", "📝 Изменить описание", "🔗 Изменить соцсети", "✅ Да, удалить", "❌ Нет, оставить"}

    @dp.message.middleware()
    async def reset_state_middleware(handler, event, data):
        if isinstance(event, types.Message) and event.text in MENU_BUTTONS:
            state = data.get("state")
            if state is not None and await state.get_state() is not None:
                await state.clear()
        return await handler(event, data)

    ADMIN_IDS_STR = os.getenv("ADMIN_ID", "")

    ADMIN_IDS = {
        int(x.strip())
        for x in ADMIN_IDS_STR.split(",")
        if x.strip().isdigit()
    }

    main_menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👤 Мой профиль"), KeyboardButton(text="📅 Афиша")],
            [KeyboardButton(text="📰 Кпоп Липецк"), KeyboardButton(text="🏢 Аренда залов")],
            [KeyboardButton(text="💕 Костюмы и пошив"), KeyboardButton(text="🎥 Видеографы")],
            [KeyboardButton(text="❄️ Проекты"), KeyboardButton(text="📹 Челленджи")]
        ],
        resize_keyboard=True
    )

    profile_menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✏️ Редактировать профиль")],
            [KeyboardButton(text="📝 Мои объявления")],
            [KeyboardButton(text="⚙️ Настройки приватности")],
            [KeyboardButton(text="🗑️ Удалить профиль")],
            [KeyboardButton(text="⬅️ Назад")]
        ],
        resize_keyboard=True
    )

    edit_menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✏️ Изменить имя")],
            [KeyboardButton(text="💃 Изменить опыт")],
            [KeyboardButton(text="🎂 Изменить возраст")],
            [KeyboardButton(text="📝 Изменить описание")],
            [KeyboardButton(text="🔗 Изменить соцсети")],
            [KeyboardButton(text="⬅️ Назад")]
        ],
        resize_keyboard=True
    )

    confirm_menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Да, удалить")],
            [KeyboardButton(text="❌ Нет, оставить")]
        ],
        resize_keyboard=True
    )

    admin_menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👥 Все пользователи"), KeyboardButton(text="📊 Статистика")],
            [KeyboardButton(text="🏢 Модерация залов"), KeyboardButton(text="💕 Костюмы и пошив")],
            [KeyboardButton(text="🎥 Видеографы"), KeyboardButton(text="💕 Модерация костюмов")],
            [KeyboardButton(text="❄️ Проекты"), KeyboardButton(text="⚙️ Модерация проектов")],
            [KeyboardButton(text="👤 Мой профиль")]
        ],
        resize_keyboard=True
    )

    print("Бот создан!")
        # Сброс состояния при нажатии кнопок меню во время заполнения формы
        # Middleware для сброса состояния при нажатии кнопок меню
    MENU_BUTTONS = {
        "👤 Мой профиль", "📅 Афиша", "📰 Кпоп Липецк", "🏢 Аренда залов",
        "💕 Костюмы и пошив", "🎥 Видеографы", "❄️ Проекты", "📹 Челленджи",
        "✏️ Редактировать профиль", "📝 Мои объявления", "⚙️ Настройки приватности",
        "🗑️ Удалить профиль", "⬅️ Назад", "👥 Все пользователи", "📊 Статистика",
        "🏢 Модерация залов", "💕 Модерация костюмов", "⚙️ Модерация проектов",
        "✏️ Изменить имя", "💃 Изменить опыт", "🎂 Изменить возраст",
        "📝 Изменить описание", "🔗 Изменить соцсети",
        "✅ Да, удалить", "❌ Нет, оставить"
    }

    @dp.message.middleware()
    async def clear_state_middleware(handler, event, data):
        if isinstance(event, types.Message) and event.text in MENU_BUTTONS:
            state = data.get('state')
            if state and await state.get_state() is not None:
                await state.clear()
        return await handler(event, data)
    @dp.message(CommandStart())
    async def command_start_handler(message: types.Message, state: FSMContext):
        await state.clear()
        await add_user(message.from_user.id, message.from_user.username)

        ADMIN_IDS_STR = os.getenv("ADMIN_ID", "")
        ADMIN_IDS = [
            int(x.strip())
            for x in ADMIN_IDS_STR.split(",")
            if x.strip()
        ]
        if message.from_user.id in ADMIN_IDS:
            await message.answer(
                "Добро пожаловать в панель администратора!",
                reply_markup=admin_menu
            )
            return

        await message.answer(
            f"Привет, {message.from_user.full_name}! 🎄\n\n"
            "Я бот K-pop сообщества Липецка! Вот что я умею:\n\n"
            "👤 <b>Мой профиль</b> — заполни анкету, редактируй данные, настраивай приватность\n\n"
            "📝 <b>Мои объявления</b> — все твои посты в одном месте, можно удалить неактуальные\n\n"
            "📅 <b>Афиша</b> — актуальные мероприятия K-pop сообщества\n\n"
            "📰 <b>Кпоп Липецк</b> — новости групп города и сообщества\n\n"
            "🏢 <b>Аренда залов</b> — найди зал для тренировок или сдай свой\n\n"
            "💕 <b>Костюмы и пошив</b> — для мастеров, которые шьют костюмы и для тех кто ищет себе мастера\n\n"
            "🎥 <b>Видеографы</b> — съёмка каверов\n\n"
            "❄️ <b>Проекты</b> — собери команду для кавера: ищи танцоров или оставь свою анкету\n\n"
            "📹 <b>Челленджи</b> — танцевальные челленджи сообщества\n\n"
            "Выбери раздел в меню ниже 👇",
            reply_markup=main_menu,
            parse_mode="HTML"
        )

    @dp.message(F.text == "👤 Мой профиль")
    async def show_profile(message: types.Message, state: FSMContext):
        profile = await get_profile_full(message.from_user.id)

        if not profile:
            await message.answer(
                "Давай заполним твою анкету! 🤖\n\n"
                "1. Как тебя зовут?"
            )
            await state.set_state(ProfileForm.name)
            return

        name = profile.get('name') or "Не указано"
        exp = profile.get('experience') or "Не указано"

        if profile.get('hide_age', 1) == 0 and profile.get('age'):
            age_str = str(profile['age'])
        else:
            age_str = "Скрыт 🔒"

        desc = profile.get('description') or "Не указано"

        if profile.get('visibility_socials', 0) == 1:
            socials = profile.get('social_links') or "Не указаны"
        else:
            socials = "Скрыты 🔒"

        text = (
            f"👤 <b>{name}</b>\n\n"
            f"💃 Опыт: {exp}\n"
            f"🎂 Возраст: {age_str}\n"
            f"📝 О себе: {desc}\n"
            f"🔗 Соцсети: {socials}\n"
        )

        await message.answer(text, parse_mode="HTML", reply_markup=profile_menu)

    @dp.message(F.text == "📝 Мои объявления")
    async def my_posts_handler(message: types.Message, state: FSMContext):
        await state.clear()
        user_id = message.from_user.id

        # Получаем все объявления и фильтруем по автору
        all_costumes = await get_all_costumes()
        my_posts = [c for c in all_costumes if c.get('created_by') == user_id]

        if not my_posts:
            await message.answer(
                "📝 <b>Мои объявления</b>\n\n"
                "У тебя пока нет объявлений.\n\n"
                "Подай первое в разделах:\n"
                "• 💕 Костюмы и пошив\n"
                "• 🎥 Видеографы\n"
                "• ❄️ Проекты",
                reply_markup=profile_menu,
                parse_mode="HTML"
            )
            return

        await message.answer(f"📝 <b>Мои объявления:</b> {len(my_posts)}\n", parse_mode="HTML")

        for post in my_posts:
            # Определяем категорию
            if post['category'] == 'sewing':
                cat_text = "✂️ Пошив на заказ"
            elif post['category'] == 'order':
                cat_text = "📋 Заказ на пошив"
            elif post['category'] == 'videographer':
                cat_text = "🎥 Видеограф"
            elif post['category'] == 'search':
                cat_text = "🔎 Ищу танцора"
            elif post['category'] == 'profile':
                cat_text = "📋 Анкета танцора"
            else:
                cat_text = post['category']

            status_text = "✅ Опубликовано" if post.get('is_approved') == 1 else "⏳ На модерации"

            text = (
                f"{cat_text}\n"
                f"📄 {status_text}\n\n"
                f"👤 <b>{post['title']}</b>\n\n"
                f"📝 {post['description']}\n\n"
                f"📞 {post['contact']}"
            )

            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"my_post_delete_{post['id']}")]
            ])

            if post.get('photo_file_id'):
                await message.answer_photo(post['photo_file_id'], caption=text, reply_markup=keyboard, parse_mode="HTML")
            else:
                await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

    @dp.callback_query(F.data.startswith("my_post_delete_"))
    async def my_post_delete_handler(callback: types.CallbackQuery):
        post_id = int(callback.data.split("_")[3])

        # Проверяем, что пост принадлежит пользователю
        post = await get_costume_by_id(post_id)

        if not post or post.get('created_by') != callback.from_user.id:
            await callback.answer("⛔ Это не твоё объявление.", show_alert=True)
            return

        # Показываем подтверждение
        text = (
            f"⚠️ <b>Удалить объявление?</b>\n\n"
            f"👤 {post['title']}\n\n"
            f"Это действие нельзя отменить."
        )

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"confirm_my_post_delete_{post_id}")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_my_post_delete")]
        ])

        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
        await callback.answer()

    @dp.callback_query(F.data.startswith("confirm_my_post_delete_"))
    async def confirm_my_post_delete_handler(callback: types.CallbackQuery):
        post_id = int(callback.data.split("_")[4])


        post = await get_costume_by_id(post_id)

        if not post or post.get('created_by') != callback.from_user.id:
            await callback.answer("⛔ Это не твоё объявление.", show_alert=True)
            return

        await delete_costume(post_id)

        await callback.message.edit_text("🗑️ Объявление удалено.", reply_markup=None)
        await callback.answer()

    @dp.callback_query(F.data == "cancel_my_post_delete")
    async def cancel_my_post_delete_handler(callback: types.CallbackQuery):
        await callback.message.edit_text("Удаление отменено.", reply_markup=None)
        await callback.answer()

    @dp.message(ProfileForm.name)
    async def process_name(message: types.Message, state: FSMContext):
        await state.update_data(name=message.text)
        await message.answer("Супер! \n\n2. Какой у тебя опыт в танцах?\n (Если не хочешь указывать, напиши '-')")
        await state.set_state(ProfileForm.experience)

    @dp.message(ProfileForm.experience)
    async def process_experience(message: types.Message, state: FSMContext):
        await state.update_data(experience=message.text)
        await message.answer("Отлично! \n\n3. Сколько тебе лет?\n(Если не хочешь указывать, напиши '-')")
        await state.set_state(ProfileForm.age)



    @dp.message(ProfileForm.age)
    async def process_age(message: types.Message, state: FSMContext):
        await state.update_data(age=message.text)
        user_data = await state.get_data()

        # Сохраняем анкету
        await save_profile(
            message.from_user.id,
            user_data['name'],
            user_data['experience'],
            user_data['age']
        )

        profile_text = (
            f"✅ Твоя анкета успешно сохранена!\n\n"
            f"⛄ Имя: {user_data['name']}\n"
            f"❄️ Опыт: {user_data['experience']}\n"
            f"🎁 Возраст: {user_data['age']}"
        )

        await message.answer(profile_text)
        await state.clear()

    @dp.message(F.text == "✏️ Редактировать профиль")
    async def edit_profile_handler(message: types.Message, state: FSMContext):
        await state.clear()
        await message.answer(
            "Что именно хочешь изменить?",
            reply_markup=edit_menu
        )

    @dp.message(F.text == "✏️ Изменить имя")
    async def edit_name(message: types.Message, state: FSMContext):
        await message.answer("Введи новое имя:")
        await state.set_state(EditProfileForm.name)

    @dp.message(EditProfileForm.name)
    async def save_new_name(message: types.Message, state: FSMContext):
        profile = await get_profile(message.from_user.id)
        if not profile:
            await message.answer("Анкета не найдена.")
            await state.clear()
            return

        await save_profile(
            message.from_user.id,
            message.text,
            profile[1],
            profile[2]
        )
        await state.clear()
        await message.answer("✅ Имя успешно изменено!")

    @dp.message(F.text == "💃 Изменить опыт")
    async def edit_experience(message: types.Message, state: FSMContext):
        await message.answer("Введи свой новый танцевальный опыт:")
        await state.set_state(EditProfileForm.experience)

    @dp.message(EditProfileForm.experience)
    async def save_new_experience(message: types.Message, state: FSMContext):
        profile = await get_profile(message.from_user.id)
        if not profile:
            await message.answer("Анкета не найдена.")
            await state.clear()
            return

        await save_profile(
            message.from_user.id,
            profile[0],
            message.text,
            profile[2]
        )
        await state.clear()
        await message.answer("✅ Танцевальный опыт изменён!")

    @dp.message(F.text == "🎂 Изменить возраст")
    async def edit_age(message: types.Message, state: FSMContext):
        await message.answer("Введи новый возраст:")
        await state.set_state(EditProfileForm.age)

    @dp.message(EditProfileForm.age)
    async def save_new_age(message: types.Message, state: FSMContext):
        profile = await get_profile(message.from_user.id)
        if not profile:
            await message.answer("Анкета не найдена.")
            await state.clear()
            return

        await save_profile(
            message.from_user.id,
            profile[0],
            profile[1],
            message.text
        )
        await state.clear()
        await message.answer("✅ Возраст изменён!")

    @dp.message(F.text == "🗑️ Удалить профиль")
    async def delete_profile_handler(message: types.Message, state: FSMContext):
        await state.set_state(DeleteProfileForm.confirm)

        await message.answer(
            "⚠️ Ты действительно хочешь удалить свою анкету?\n"
            "Это действие нельзя отменить.",
            reply_markup=confirm_menu
        )

    @dp.message(DeleteProfileForm.confirm, F.text == "✅ Да, удалить")
    async def confirm_delete(message: types.Message, state: FSMContext):
        await delete_profile(message.from_user.id)
        await state.clear()

        await message.answer(
            "🗑️ Твоя анкета удалена.\n"
            "Ты сможешь заполнить её заново.",
            reply_markup=main_menu
        )

    @dp.message(DeleteProfileForm.confirm, F.text == "❌ Нет, оставить")
    async def cancel_delete(message: types.Message, state: FSMContext):
        await state.clear()

        await message.answer(
            "Удаление отменено! Твоя анкета сохранена.",
            reply_markup=profile_menu
        )

    @dp.message(F.text == "⬅️ Назад")
    async def back_to_main(message: types.Message, state: FSMContext):
        await state.clear()

        await message.answer(
            "Главное меню:",
            reply_markup=main_menu
        )

    @dp.message(F.text == "👥 Все пользователи")
    async def all_users_handler(message: types.Message):
        if message.from_user.id not in ADMIN_IDS:
            await message.answer("⛔ Доступ запрещён.")
            return

        users = await get_all_users()

        if not users:
            await message.answer("Пока никто не зарегистрировался.")
            return

        await message.answer(
            f"👥 Всего пользователей: {len(users)}\n\n"
            "Список пользователей:"
        )

        for start in range(0, len(users), 15):
            chunk = users[start:start + 15]
            text = ""

            for user in chunk:
                telegram_id, username, date, name, experience, age = user

                username_text = f"@{username}" if username else "Не указан"

                if name:
                    profile_text = (
                        f"Имя: {name}\n"
                        f"Опыт: {experience}\n"
                        f"Возраст: {age}"
                    )
                else:
                    profile_text = "Анкета ещё не заполнена"

                text += (
                    f"👤 Пользователь\n"
                    f"ID: {telegram_id}\n"
                    f"Username: {username_text}\n"
                    f"Дата регистрации: {date}\n"
                    f"{profile_text}\n"
                    f"──────────────\n"
                )

            await message.answer(text)

    @dp.message(F.text == "📊 Статистика")
    async def statistics_handler(message: types.Message):
        if message.from_user.id not in ADMIN_IDS:
            await message.answer("⛔ Доступ запрещён.")
            return

        stats = await get_statistics()

        await message.answer(
            "📊 Статистика бота\n\n"
            f"👥 Всего пользователей: {stats['users']}\n"
            f"📝 Заполнено анкет: {stats['profiles']}\n"
            f"⏳ Без анкеты: {stats['without_profiles']}\n\n"
        )

    @dp.message(F.text == "⚙️ Настройки приватности")
    async def privacy_settings(message: types.Message):
        profile = await get_profile_full(message.from_user.id)
        if not profile:
            await message.answer("Сначала создай анкету через 👤 Мой профиль")
            return

        age_status = "🔒 Скрыт" if profile['hide_age'] == 1 else "🔓 Видно всем"
        socials_status = "🔓 Видно всем" if profile['visibility_socials'] == 1 else "🔒 Скрыты"

        # Создаём inline-клавиатуру (кнопки под сообщением)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"Возраст: {age_status}", callback_data="toggle_age")],
            [InlineKeyboardButton(text=f"Соцсети: {socials_status}", callback_data="toggle_socials")],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_profile")]
        ])

        await message.answer(
            "⚙️ <b>Настройки приватности</b>\n\n"
            "Нажми на кнопку, чтобы изменить настройку:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.callback_query(F.data == "toggle_age")
    async def toggle_age_handler(callback: types.CallbackQuery):
        # Переключаем возраст в базе
        new_value = await toggle_hide_age(callback.from_user.id)

        # Получаем обновлённый профиль
        profile = await get_profile_full(callback.from_user.id)
        age_status = "🔒 Скрыт" if profile['hide_age'] == 1 else "🔓 Видно всем"
        socials_status = "🔓 Видно всем" if profile['visibility_socials'] == 1 else "🔒 Скрыты"

        # Создаём новую клавиатуру с обновлённым текстом
        new_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"Возраст: {age_status}", callback_data="toggle_age")],
            [InlineKeyboardButton(text=f"Соцсети: {socials_status}", callback_data="toggle_socials")],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_profile")]
        ])

        await callback.message.edit_text(
            "⚙️ <b>Настройки приватности</b>\n\n"
            "Нажми на кнопку, чтобы изменить настройку:",
            reply_markup=new_keyboard,
            parse_mode="HTML"
        )
        await callback.answer()

    @dp.callback_query(F.data == "toggle_socials")
    async def toggle_socials_handler(callback: types.CallbackQuery):
        new_value = await toggle_visibility_socials(callback.from_user.id)
        profile = await get_profile_full(callback.from_user.id)
        age_status = "🔒 Скрыт" if profile['hide_age'] == 1 else "🔓 Видно всем"
        socials_status = "🔓 Видно всем" if profile['visibility_socials'] == 1 else "🔒 Скрыты"

        new_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"Возраст: {age_status}", callback_data="toggle_age")],
            [InlineKeyboardButton(text=f"Соцсети: {socials_status}", callback_data="toggle_socials")],
            [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_profile")]
        ])

        await callback.message.edit_text(
            "⚙️ <b>Настройки приватности</b>\n\n"
            "Нажми на кнопку, чтобы изменить настройку:",
            reply_markup=new_keyboard,
            parse_mode="HTML"
        )
        await callback.answer()

    @dp.callback_query(F.data == "back_to_profile")
    async def back_to_profile_handler(callback: types.CallbackQuery):
        await callback.answer()

        profile = await get_profile_full(callback.from_user.id)

        if not profile:
            await callback.message.delete()
            await callback.message.answer("Анкета не найдена", reply_markup=profile_menu)
            return

        name = profile.get('name') or "Не указано"
        exp = profile.get('experience') or "Не указано"
        age = profile.get('age') or "Не указан"

        text = (
            f"👤 <b>{name}</b>\n\n"
            f"💃 Опыт: {exp}\n"
            f"🎂 Возраст: {age}\n\n"
            f"Нужно ли что-то изменить?"
        )

        await callback.message.delete()

        await callback.message.answer(text, reply_markup=profile_menu, parse_mode="HTML")

    @dp.message(F.text == "📝 Изменить описание")
    async def edit_description(message: types.Message, state: FSMContext):
        await message.answer("Введи новое описание о себе:\n")
        await state.set_state(EditProfileForm.description)

    @dp.message(EditProfileForm.description)
    async def save_new_description(message: types.Message, state: FSMContext):
        success = await update_profile_field(message.from_user.id, 'description', message.text)

        if success:
            await state.clear()
            await message.answer("✅ Описание изменено!")
        else:
            await message.answer("❌ Ошибка при сохранении.")

    @dp.message(F.text == "🔗 Изменить соцсети")
    async def edit_socials(message: types.Message, state: FSMContext):
        await message.answer("Введи свои соцсети:\n")
        await state.set_state(EditProfileForm.socials)

    @dp.message(EditProfileForm.socials)
    async def save_new_socials(message: types.Message, state: FSMContext):
        success = await update_profile_field(message.from_user.id, 'social_links', message.text)

        if success:
            await state.clear()
            await message.answer("✅ Соцсети изменены!")
        else:
            await message.answer("❌ Ошибка при сохранении.")

    @dp.message(F.text == "📅 Афиша")
    async def afisha_handler(message: types.Message):
        channel_link = "https://t.me/+Hf1hUk0oq4MyOGUy"

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📅 Перейти в канал Афиши", url=channel_link)]
        ])

        await message.answer(
            "📅 <b>Афиша мероприятий</b>\n\n"
            "Все актуальные мероприятия K-pop сообщества в одном канале!\n"
            "Нажми кнопку ниже, чтобы перейти:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.message(F.text == "📹 Челленджи")
    async def challenges_handler(message: types.Message):
        channel_link = "https://t.me/+rRlBp8wbG6RjMjQy"

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📹 Перейти в канал Челленджей", url=channel_link)]
        ])

        await message.answer(
            "📹 <b>Челленджи</b>\n\n"
            "Все танцевальные челленджи K-pop сообщества в одном канале!\n"
            "Нажми кнопку ниже, чтобы перейти:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.message(F.text == "📰 Кпоп Липецк")
    async def news_handler(message: types.Message):
        # Пока ставим заглушку — ссылку вставим, когда создашь канал
        channel_link = "https://t.me/+o6LkMR8Y27A4Zjhi"

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📰 Перейти в канал Новостей", url=channel_link)]
        ])

        await message.answer(
            "📰 <b>Новости города</b>\n\n"
            "Все важные новости K-pop сообщества в одном канале!\n"
            "Нажми кнопку ниже, чтобы перейти:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.message(F.text == "🏢 Аренда залов")
    async def halls_handler(message: types.Message):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📋 Все залы", callback_data="halls_all")],
            [InlineKeyboardButton(text="➕ Добавить зал", callback_data="halls_add")]
        ])

        await message.answer(
            "🏢 <b>Аренда залов</b>\n\n"
            "Найди идеальный зал для тренировки или сдай свой!",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.callback_query(F.data == "halls_add")
    async def add_hall_start(callback: types.CallbackQuery, state: FSMContext):
        await callback.answer()
        await callback.message.delete()

        await callback.message.answer(
            "🏢 <b>Добавление зала</b>\n\n"
            "Давай заполним анкету зала!\n\n"
            "1. Как называется зал?",
            reply_markup=main_menu,
            parse_mode="HTML"
        )
        await state.set_state(HallForm.name)

    @dp.message(HallForm.name)
    async def hall_name(message: types.Message, state: FSMContext):
        await state.update_data(name=message.text)
        await message.answer("2. Какой адрес у зала?")
        await state.set_state(HallForm.address)

    @dp.message(HallForm.address)
    async def hall_address(message: types.Message, state: FSMContext):
        await state.update_data(address=message.text)
        await message.answer("3. Какая цена аренды? (например: 500 руб/час)")
        await state.set_state(HallForm.price)

    @dp.message(HallForm.price)
    async def hall_price(message: types.Message, state: FSMContext):
        await state.update_data(price=message.text)
        await message.answer("4. Какой размер зала? (например: 50 кв.м)")
        await state.set_state(HallForm.size)

    @dp.message(HallForm.size)
    async def hall_size(message: types.Message, state: FSMContext):
        await state.update_data(size=message.text)
        await message.answer("5. Опиши зал (зеркала, покрытие, оборудование и т.д.)")
        await state.set_state(HallForm.description)

    @dp.message(HallForm.description)
    async def hall_description(message: types.Message, state: FSMContext):
        await state.update_data(description=message.text)
        await message.answer("6. Контакт для связи (телефон, @username или ссылка)")
        await state.set_state(HallForm.contact)

    @dp.message(HallForm.contact)
    async def hall_contact(message: types.Message, state: FSMContext):
        await state.update_data(contact=message.text)

        await message.answer(
            "7. Отправь фото зала (или напиши '-', если фото нет):"
        )
        await state.set_state(HallForm.photo)

    @dp.message(HallForm.photo)
    async def hall_photo(message: types.Message, state: FSMContext):

        photo_file_id = None
        if message.photo:
            photo_file_id = message.photo[-1].file_id

        await state.update_data(photo=photo_file_id)

        data = await state.get_data()

        is_admin = message.from_user.id in ADMIN_IDS

        is_approved = 1 if is_admin else 0

        # Сохраняем в базу
        await add_hall(
            name=data['name'],
            address=data['address'],
            price=data['price'],
            size=data['size'],
            description=data['description'],
            contact=data['contact'],
            photo_file_id=data['photo'],
            created_by=message.from_user.id,
            is_approved=is_approved
        )

        await state.clear()

        if is_admin:
            await message.answer(
                "✅ <b>Зал успешно добавлен и опубликован!</b>\n\n"
                f"📍 Название: {data['name']}\n"
                f"🏠 Адрес: {data['address']}\n"
                f"💰 Цена: {data['price']}\n"
                f"📐 Размер: {data['size']}\n"
                f"📝 Описание: {data['description']}\n"
                f"📞 Контакт: {data['contact']}\n\n"
                "Теперь другие пользователи смогут найти этот зал!",
                reply_markup=main_menu,
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "✅ <b>Зал отправлен на модерацию!</b>\n\n"
                f"📍 Название: {data['name']}\n"
                f"🏠 Адрес: {data['address']}\n"
                f"💰 Цена: {data['price']}\n"
                f"📐 Размер: {data['size']}\n"
                f"📝 Описание: {data['description']}\n"
                f"📞 Контакт: {data['contact']}\n\n"
                "Администратор проверит и опубликует зал.",
                reply_markup=main_menu,
                parse_mode="HTML"
            )

        await message.answer(
            "✅ <b>Зал успешно добавлен!</b>\n\n"
            f"📍 Название: {data['name']}\n"
            f"🏠 Адрес: {data['address']}\n"
            f"💰 Цена: {data['price']}\n"
            f"📐 Размер: {data['size']}\n"
            f"📝 Описание: {data['description']}\n"
            f"📞 Контакт: {data['contact']}\n\n"
            "Теперь другие пользователи смогут найти твой зал!",
            reply_markup=main_menu,
            parse_mode="HTML"
        )

    @dp.message(F.text == "🏢 Модерация залов")
    async def moderate_halls_handler(message: types.Message):
        if message.from_user.id not in ADMIN_IDS:
            await message.answer("⛔ Доступ запрещён.")
            return

        pending_halls = await get_pending_halls()

        if not pending_halls:
            await message.answer("✅ Нет залов на модерацию.", reply_markup=admin_menu)
            return

        await message.answer(f"🏢 <b>Залы на модерацию:</b> {len(pending_halls)}\n", parse_mode="HTML")

        for hall in pending_halls:
            text = (
                f"📍 <b>{hall['name']}</b>\n"
                f"🏠 Адрес: {hall['address']}\n"
                f"💰 Цена: {hall['price']}\n"
                f"📐 Размер: {hall['size']}\n"
                f"📝 Описание: {hall['description']}\n"
                f"📞 Контакт: {hall['contact']}\n"
            )

            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_hall_{hall['id']}")],
                [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"reject_hall_{hall['id']}")]
            ])

            # Если есть фото, отправляем с фото
            if hall['photo_file_id']:
                await message.answer_photo(hall['photo_file_id'], caption=text, reply_markup=keyboard,
                                           parse_mode="HTML")
            else:
                await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

    @dp.callback_query(F.data.startswith("approve_hall_"))
    async def approve_hall_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        hall_id = int(callback.data.split("_")[2])
        hall = await get_hall_by_id(hall_id)

        await approve_hall(hall_id)

        await callback.message.delete()
        await callback.message.answer("✅ Зал одобрен и опубликован!", reply_markup=admin_menu)
        await callback.answer()

        if hall and hall.get('created_by'):
            try:
                await bot.send_message(
                    hall['created_by'],
                    "✅ <b>Твой зал одобрен и опубликован!</b>\n\n"
                    "Теперь другие пользователи могут его увидеть.",
                    parse_mode="HTML"
                )
            except Exception:
                pass

    @dp.callback_query(F.data.startswith("reject_hall_"))
    async def reject_hall_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        hall_id = int(callback.data.split("_")[2])
        hall = await get_hall_by_id(hall_id)

        await reject_hall(hall_id)

        await callback.message.delete()
        await callback.message.answer("❌ Зал отклонён и удалён.", reply_markup=admin_menu)
        await callback.answer()

        if hall and hall.get('created_by'):
            try:
                await bot.send_message(
                    hall['created_by'],
                    "❌ <b>Твой зал отклонён.</b>\n\n"
                    "Попробуй подать объявление ещё раз.",
                    parse_mode="HTML"
                )
            except Exception:
                pass

    @dp.callback_query(F.data == "halls_all")
    async def show_all_halls(callback: types.CallbackQuery):
        halls = await get_all_halls()

        if not halls:
            await callback.answer("Пока нет залов 😢", show_alert=True)
            return

        is_admin = callback.from_user.id in ADMIN_IDS

        for hall in halls:
            text = (
                f"📍 <b>{hall['name']}</b>\n"
                f"🏠 Адрес: {hall['address']}\n"
                f"💰 Цена: {hall['price']}\n"
                f"📐 Размер: {hall['size']}\n"
                f"📝 Описание: {hall['description']}\n"
                f"📞 Контакт: {hall['contact']}"
            )

            # Если админ — добавляем кнопку удаления
            if is_admin:
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🗑️ Удалить зал", callback_data=f"delete_hall_{hall['id']}")]
                ])
            else:
                keyboard = None

            if hall['photo_file_id']:
                await callback.message.answer_photo(hall['photo_file_id'], caption=text, reply_markup=keyboard,
                                                    parse_mode="HTML")
            else:
                await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")

        await callback.answer()

    @dp.callback_query(F.data.startswith("delete_hall_"))
    async def delete_hall_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        hall_id = int(callback.data.split("_")[2])
        hall = await get_hall_by_id(hall_id)

        if not hall:
            await callback.answer("❌ Зал не найден.", show_alert=True)
            return

        # Показываем подтверждение
        text = (
            f"⚠️ <b>Удалить зал?</b>\n\n"
            f"📍 {hall['name']}\n"
            f"🏠 {hall['address']}\n\n"
            f"Это действие нельзя отменить."
        )

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"confirm_delete_hall_{hall_id}")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_delete_hall")]
        ])

        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
        await callback.answer()

    @dp.callback_query(F.data.startswith("confirm_delete_hall_"))
    async def confirm_delete_hall_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        hall_id = int(callback.data.split("_")[3])
        await delete_hall(hall_id)

        await callback.message.edit_text("🗑️ Зал успешно удалён.", reply_markup=None)
        await callback.answer()

    @dp.callback_query(F.data == "cancel_delete_hall")
    async def cancel_delete_hall_handler(callback: types.CallbackQuery):
        await callback.answer("Удаление отменено")


    @dp.callback_query(F.data == "costume_category_sewing")
    async def show_sewing_costumes(callback: types.CallbackQuery):
        await callback.answer()

        costumes = await get_costumes_by_category("sewing")

        if not costumes:
            await callback.message.edit_text(
                "✂️ <b>Пошив на заказ</b>\n\n"
                "Пока нет объявлений в этой категории.",
                reply_markup=None,
                parse_mode="HTML"
            )
            return

        is_admin = callback.from_user.id in ADMIN_IDS

        await callback.message.edit_text(
            "✂️ <b>Пошив на заказ</b>\n\n"
            f"Найдено объявлений: {len(costumes)}",
            reply_markup=None,
            parse_mode="HTML"
        )

        for costume in costumes:
            text = (
                f"✂️ <b>МАСТЕР: {costume['title']}</b>\n\n"
                f"📝 {costume['description']}\n\n"
                f"💰 Стоимость работ: {costume['price']}\n"
                f"📏 Работает с размерами: {costume['size'] or 'Любые'}\n\n"
                f"📞 Связаться: {costume['contact']}"
            )

            if is_admin:
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"delete_costume_{costume['id']}")]
                ])
            else:
                keyboard = None

            if costume['photo_file_id']:
                await callback.message.answer_photo(
                    costume['photo_file_id'],
                    caption=text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
            else:
                await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")

    @dp.callback_query(F.data == "costume_category_order")
    async def show_order_costumes(callback: types.CallbackQuery):
        await callback.answer()

        costumes = await get_costumes_by_category("order")

        if not costumes:
            await callback.message.edit_text(
                "📋 <b>Заказ на пошив</b>\n\n"
                "Пока нет объявлений в этой категории.",
                reply_markup=None,
                parse_mode="HTML"
            )
            return

        is_admin = callback.from_user.id in ADMIN_IDS

        await callback.message.edit_text(
            "📋 <b>Заказ на пошив</b>\n\n"
            f"Найдено объявлений: {len(costumes)}",
            reply_markup=None,
            parse_mode="HTML"
        )

        for costume in costumes:
            text = (
                f"📋 <b>ИЩУ МАСТЕРА: {costume['title']}</b>\n\n"
                f"📝 {costume['description']}\n\n"
                f"💰 Мой бюджет: {costume['price']}\n"
                f"📏 Мой размер: {costume['size'] or 'Не указан'}\n\n"
                f"📞 Связаться: {costume['contact']}"
            )

            if is_admin:
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"delete_costume_{costume['id']}")]
                ])
            else:
                keyboard = None

            if costume['photo_file_id']:
                await callback.message.answer_photo(
                    costume['photo_file_id'],
                    caption=text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
            else:
                await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")

    @dp.callback_query(F.data == "costume_add")
    async def add_costume_start(callback: types.CallbackQuery, state: FSMContext):
        await callback.answer()

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✂️ Пошив на заказ (для мастеров)", callback_data="form_cat_sewing")],
            [InlineKeyboardButton(text="📋 Заказ на пошив (для поиска мастера)", callback_data="form_cat_order")]
        ])

        await callback.message.edit_text(
            "➕ <b>Подать объявление</b>\n\n"
            "Выбери тип объявления:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.callback_query(F.data.startswith("form_cat_"))
    async def costume_category_selected(callback: types.CallbackQuery, state: FSMContext):
        await callback.answer()

        category = callback.data.split("_")[2]
        await state.update_data(category=category)

        await callback.message.delete()

        if category == "sewing":
            await callback.message.answer(
                "✂️ <b>Анкета мастера</b>\n\n"
                "1. Напиши заголовок ",
                reply_markup=main_menu,
                parse_mode="HTML"
            )
        else:
            await callback.message.answer(
                "📋 <b>Анкета заказчика</b>\n\n"
                "1. На какой кавер нужен костюм? ",
                reply_markup=main_menu,
                parse_mode="HTML"
            )

        await state.set_state(CostumeForm.title)

    @dp.message(CostumeForm.title)
    async def costume_title(message: types.Message, state: FSMContext):
        await state.update_data(title=message.text)
        data = await state.get_data()

        if data.get('category') == "sewing":
            await message.answer("2. Отправь фото примеров твоих работ (или напиши '-', если нет)")
            await state.set_state(CostumeForm.photo)
        elif data.get('category') == "videographer":
            await message.answer("2. Опиши свои услуги ")
            await state.set_state(CostumeForm.description)
        else:
            await message.answer("2. В какой срок нужен костюм?")
            await state.set_state(CostumeForm.size)

    @dp.message(CostumeForm.size)
    async def costume_size(message: types.Message, state: FSMContext):
        await state.update_data(size=message.text)
        await message.answer("3. Укажи свой бюджет ")
        await state.set_state(CostumeForm.price)

    @dp.message(CostumeForm.description)
    async def costume_description(message: types.Message, state: FSMContext):
        await state.update_data(description=message.text)
        data = await state.get_data()

        if data.get('category') == "videographer":
            await message.answer("3. Отправь фото/видео примеров твоих работ (или напиши '-', если нет)")
            await state.set_state(CostumeForm.photo)
        elif data.get('category') == "sewing":
            await message.answer("3. Укажи ценовой диапазон ")
            await state.set_state(CostumeForm.price)
        else:
            await message.answer("3. Укажи свой бюджет ")
            await state.set_state(CostumeForm.price)

    @dp.message(CostumeForm.price)
    async def costume_price(message: types.Message, state: FSMContext):
        await state.update_data(price=message.text)
        data = await state.get_data()

        if data.get('category') == "videographer":
            # Для видеографа этот шаг не должен срабатывать, но на всякий случай
            await message.answer("4. Твой юзернейм для связи ")
            await state.set_state(CostumeForm.contact)
        elif data.get('category') == "sewing":
            await message.answer("4. Твой юзернейм для связи ")
            await state.set_state(CostumeForm.contact)
        else:
            await message.answer("4. Пришли фото или опиши костюм")
            await state.set_state(CostumeForm.contact)

    @dp.message(CostumeForm.contact)
    async def costume_contact(message: types.Message, state: FSMContext):
        await state.update_data(contact=message.text)
        data = await state.get_data()

        is_admin = message.from_user.id in ADMIN_IDS
        is_approved = 1 if is_admin else 0

        await add_costume(
            category=data['category'],
            title=data['title'],
            description=data.get('description', ''),
            price=data.get('price', ''),
            size=data.get('size', ''),
            city="",
            contact=data['contact'],
            photo_file_id=data.get('photo'),
            created_by=message.from_user.id,
            is_approved=is_approved
        )

        await state.clear()

        if is_admin:
            await message.answer(
                "✅ <b>Объявление опубликовано!</b>\n\n"
                f"👗 {data['title']}\n"
                f"💰 {data.get('price', '')}\n\n"
                "Теперь другие пользователи увидят твоё объявление!",
                reply_markup=main_menu,
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "✅ <b>Объявление отправлено на модерацию!</b>\n\n"
                f"👗 {data['title']}\n"
                f"💰 {data.get('price', '')}\n\n"
                "Администратор проверит и опубликует.",
                reply_markup=main_menu,
                parse_mode="HTML"
            )

    @dp.message(CostumeForm.photo)
    async def costume_photo(message: types.Message, state: FSMContext):
        photo_file_id = None
        if message.photo:
            photo_file_id = message.photo[-1].file_id

        await state.update_data(photo=photo_file_id)
        data = await state.get_data()

        if data.get('category') == "sewing":
            await message.answer("3. Укажи ценовой диапазон ")
            await state.set_state(CostumeForm.price)
        elif data.get('category') == "videographer":
            await message.answer("4. Твой юзернейм для связи ")
            await state.set_state(CostumeForm.contact)
        else:
            is_admin = message.from_user.id in ADMIN_IDS
            is_approved = 1 if is_admin else 0

            await add_costume(
                category=data['category'],
                title=data['title'],
                description=data.get('description', ''),
                price=data.get('price', ''),
                size=data.get('size', ''),
                city="",
                contact=data.get('contact', ''),
                photo_file_id=photo_file_id,
                created_by=message.from_user.id,
                is_approved=is_approved
            )

            await state.clear()

            if is_admin:
                await message.answer(
                    "✅ <b>Объявление опубликовано!</b>\n\n"
                    f"👗 {data['title']}\n"
                    "Теперь другие пользователи увидят твоё объявление!",
                    reply_markup=main_menu,
                    parse_mode="HTML"
                )
            else:
                await message.answer(
                    "✅ <b>Объявление отправлено на модерацию!</b>\n\n"
                    f"👗 {data['title']}\n"
                    "Администратор проверит и опубликует.",
                    reply_markup=main_menu,
                    parse_mode="HTML"
                )

    @dp.message(F.text == "💕 Костюмы и пошив")
    async def costumes_handler(message: types.Message, state: FSMContext):
        await state.clear()

        is_admin = message.from_user.id in ADMIN_IDS

        if is_admin:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✂️ Пошив", callback_data="costume_category_sewing"),
                 InlineKeyboardButton(text="📋 Заказ", callback_data="costume_category_order")],
                [InlineKeyboardButton(text="➕ Подать", callback_data="costume_add"),
                 InlineKeyboardButton(text="⚙️ Управление", callback_data="costume_admin_panel")]
            ])
        else:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✂️ Пошив", callback_data="costume_category_sewing"),
                 InlineKeyboardButton(text="📋 Заказ", callback_data="costume_category_order")],
                [InlineKeyboardButton(text="➕ Подать", callback_data="costume_add")]
            ])

        await message.answer(
            "💕 <b>Костюмы и пошив</b>\n\n"
            "• ✂️ Пошив на заказ — мастера, которые шьют костюмы\n"
            "• 📋 Заказ на пошив — объявления от тех, кто ищет мастера\n\n"
            "Выбери раздел:",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.callback_query(F.data.startswith("approve_costume_"))
    async def approve_costume_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        parts = callback.data.split("_")
        costume_id = int(parts[-1])

        # Получаем пост, чтобы узнать автора
        costume = await get_costume_by_id(costume_id)

        await approve_costume(costume_id)

        await callback.message.delete()
        await callback.message.answer("✅ Объявление одобрено и опубликовано!", reply_markup=admin_menu)
        await callback.answer()

        # Уведомляем автора
        if costume and costume.get('created_by'):
            try:
                await bot.send_message(
                    costume['created_by'],
                    "✅ <b>Твоё объявление одобрено и опубликовано!</b>\n\n"
                    "Теперь другие пользователи могут его увидеть.\n\n"
                    "Управлять своими объявлениями можно в разделе 👤 Мой профиль → 📝 Мои объявления.",
                    parse_mode="HTML"
                )
            except Exception:
                pass  # Если пользователь не запускал бота — ничего не делаем

    @dp.callback_query(F.data.startswith("reject_costume_"))
    async def reject_costume_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        parts = callback.data.split("_")
        costume_id = int(parts[-1])

        # Получаем пост, чтобы узнать автора
        costume = await get_costume_by_id(costume_id)

        await reject_costume(costume_id)

        await callback.message.delete()
        await callback.message.answer("❌ Объявление отклонено и удалено.", reply_markup=admin_menu)
        await callback.answer()

        # Уведомляем автора
        if costume and costume.get('created_by'):
            try:
                await bot.send_message(
                    costume['created_by'],
                    "❌ <b>Твоё объявление отклонено.</b>\n\n"
                    "К сожалению, оно не соответствует правилам.\n\n"
                    "Попробуй подать объявление ещё раз, проверив информацию.",
                    parse_mode="HTML"
                )
            except Exception:
                pass

    @dp.callback_query(F.data.startswith("delete_costume_"))
    async def delete_costume_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        costume_id = int(callback.data.split("_")[2])
        costume = await get_costume_by_id(costume_id)

        if not costume:
            await callback.answer("❌ Объявление не найдено.", show_alert=True)
            return

        text = (
            f"⚠️ <b>Удалить объявление?</b>\n\n"
            f"👗 {costume['title']}\n"
            f"💰 {costume['price']}\n\n"
            f"Это действие нельзя отменить."
        )

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"confirm_delete_costume_{costume_id}")],
            [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_delete_costume")]
        ])

        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
        await callback.answer()

    @dp.callback_query(F.data.startswith("confirm_delete_costume_"))
    async def confirm_delete_costume_handler(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        costume_id = int(callback.data.split("_")[3])
        await delete_costume(costume_id)

        await callback.message.edit_text("🗑️ Объявление успешно удалено.", reply_markup=None)
        await callback.answer()

    @dp.callback_query(F.data == "cancel_delete_costume")
    async def cancel_delete_costume_handler(callback: types.CallbackQuery):
        await callback.answer("Удаление отменено")

    @dp.message(F.text == "💕 Модерация костюмов")
    async def moderate_costumes_handler(message: types.Message):
        if message.from_user.id not in ADMIN_IDS:
            await message.answer("⛔ Доступ запрещён.")
            return

        pending_costumes = await get_pending_costumes()

        if not pending_costumes:
            await message.answer("✅ Нет объявлений на модерацию.", reply_markup=admin_menu)
            return

        await message.answer(f"💕 <b>Объявления на модерацию:</b> {len(pending_costumes)}\n", parse_mode="HTML")

        for costume in pending_costumes:
            category_text = "✂️ Пошив на заказ" if costume['category'] == 'sewing' else "📋 Заказ на пошив"

            text = (
                f"{category_text}\n\n"
                f"👗 <b>{costume['title']}</b>\n"
                f"💰 Цена: {costume['price']}\n"
                f"📝 Описание: {costume['description']}\n"
                f"📞 Контакт: {costume['contact']}\n"
            )

            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_costume_{costume['id']}")],
                [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"reject_costume_{costume['id']}")]
            ])

            if costume['photo_file_id']:
                await message.answer_photo(costume['photo_file_id'], caption=text, reply_markup=keyboard, parse_mode="HTML")
            else:
                await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

    @dp.callback_query(F.data == "costume_admin_panel")
    async def costume_admin_panel(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        await callback.answer()

        all_costumes = await get_all_costumes()
        pending_costumes = await get_pending_costumes()

        if not all_costumes and not pending_costumes:
            await callback.message.edit_text(
                "⚙️ <b>Управление объявлениями</b>\n\n"
                "Пока нет объявлений.",
                reply_markup=None,
                parse_mode="HTML"
            )
            return

        await callback.message.edit_text(
            "⚙️ <b>Управление объявлениями</b>\n\n"
            f"✅ Опубликовано: {len(all_costumes)}\n"
            f"⏳ На модерации: {len(pending_costumes)}\n\n"
            "Нажми на категорию для управления:",
            reply_markup=None,
            parse_mode="HTML"
        )

        if all_costumes:
            await callback.message.answer("✅ <b>Опубликованные объявления:</b>", parse_mode="HTML")

            for costume in all_costumes:
                category_text = "✂️ Пошив" if costume['category'] == 'sewing' else "📋 Заказ"

                text = (
                    f"{category_text}\n"
                    f"👗 <b>{costume['title']}</b>\n"
                    f"💰 {costume['price']}\n"
                    f"📞 {costume['contact']}"
                )

                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"delete_costume_{costume['id']}")]
                ])

                if costume['photo_file_id']:
                    await callback.message.answer_photo(
                        costume['photo_file_id'],
                        caption=text,
                        reply_markup=keyboard,
                        parse_mode="HTML"
                    )
                else:
                    await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")

        if pending_costumes:
            await callback.message.answer("⏳ <b>На модерации:</b>", parse_mode="HTML")

            for costume in pending_costumes:
                category_text = "✂️ Пошив" if costume['category'] == 'sewing' else "📋 Заказ"

                text = (
                    f"{category_text}\n"
                    f"👗 <b>{costume['title']}</b>\n"
                    f"💰 {costume['price']}\n"
                    f"📞 {costume['contact']}"
                )

                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_costume_{costume['id']}")],
                    [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"reject_costume_{costume['id']}")]
                ])

                if costume['photo_file_id']:
                    await callback.message.answer_photo(
                        costume['photo_file_id'],
                        caption=text,
                        reply_markup=keyboard,
                        parse_mode="HTML"
                    )
                else:
                    await callback.message.answer(text, reply_markup=keyboard, parse_mode="HTML")

    # ===== ВИДЕОГРАФЫ =====
    @dp.message(F.text == "🎥 Видеографы")
    async def videographers_handler(message: types.Message, state: FSMContext):
        await state.clear()
        is_admin = message.from_user.id in ADMIN_IDS

        videographers = await get_costumes_by_category("videographer")

        if not videographers:
            buttons = []
            row = [InlineKeyboardButton(text="➕ Подать объявление", callback_data="videographer_add")]
            if is_admin:
                row.append(InlineKeyboardButton(text="⚙️ Управление", callback_data="videographer_admin"))
            buttons.append(row)

            await message.answer(
                "🎥 <b>Видеографы</b>\n\n"
                "Пока нет объявлений в этой категории.\n\n"
                "Хочешь стать первым? Нажми кнопку ниже!",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
                parse_mode="HTML"
            )
            return

        # Собираем ВСЕ объявления в одно сообщение
        text = "🎥 <b>Видеографы</b>\n\n"
        text += f"Найдено объявлений: {len(videographers)}\n\n"
        text += "━━━━━━━━━━━━━━━━━━\n\n"

        for i, v in enumerate(videographers, 1):
            text += (
                f"<b>{i}. {v['title']}</b>\n"
                f"📞 {v['contact']}\n"
                f"🎬 Работы: {v['description']}\n\n"
                f"━━━━━━━━━━━━━━━━━━\n\n"
            )

        buttons = [[InlineKeyboardButton(text="➕ Подать объявление", callback_data="videographer_add")]]
        if is_admin:
            buttons.append([InlineKeyboardButton(text="⚙️ Управление", callback_data="videographer_admin")])

        await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="HTML")

    @dp.callback_query(F.data == "videographer_add")
    async def videographer_add_start(callback: types.CallbackQuery, state: FSMContext):
        await callback.answer()
        await callback.message.delete()

        await callback.message.answer(
            "🎥 <b>Анкета видеографа</b>\n\n"
            "1. Напиши заголовок  ",
            reply_markup=main_menu,
            parse_mode="HTML"
        )
        await state.update_data(category="videographer")
        await state.set_state(CostumeForm.title)

    @dp.message(CostumeForm.title)
    async def videographer_title(message: types.Message, state: FSMContext):
        data = await state.get_data()
        if data.get('category') != "videographer":
            return

        await state.update_data(title=message.text)
        await message.answer("2. Опиши свои услуги ")
        await state.set_state(CostumeForm.description)

    @dp.message(CostumeForm.description)
    async def videographer_description(message: types.Message, state: FSMContext):
        data = await state.get_data()
        if data.get('category') != "videographer":
            return

        await state.update_data(description=message.text)
        await message.answer("3. Отправь фото/видео примеров твоих работ (или напиши '-', если нет)")
        await state.set_state(CostumeForm.photo)

    @dp.message(CostumeForm.photo)
    async def videographer_photo(message: types.Message, state: FSMContext):
        data = await state.get_data()
        if data.get('category') != "videographer":
            return

        photo_file_id = None
        if message.photo:
            photo_file_id = message.photo[-1].file_id

        await state.update_data(photo=photo_file_id)
        await message.answer("4. Твой юзернейм для связи ")
        await state.set_state(CostumeForm.contact)

    @dp.message(CostumeForm.description)
    async def videographer_description(message: types.Message, state: FSMContext):
        data = await state.get_data()
        if data.get('category') != "videographer":
            return

        await state.update_data(description=message.text)
        await message.answer("3. Отправь фото/видео примеров твоих работ (или напиши '-', если нет)")
        await state.set_state(CostumeForm.photo)

    @dp.message(CostumeForm.photo)
    async def videographer_photo(message: types.Message, state: FSMContext):
        data = await state.get_data()
        if data.get('category') != "videographer":
            return

        photo_file_id = None
        if message.photo:
            photo_file_id = message.photo[-1].file_id

        await state.update_data(photo=photo_file_id)
        await message.answer("4. Твой юзернейм для связи ")
        await state.set_state(CostumeForm.contact)

    @dp.message(CostumeForm.contact)
    async def videographer_contact(message: types.Message, state: FSMContext):
        data = await state.get_data()
        if data.get('category') != "videographer":
            return

        await state.update_data(contact=message.text)

        is_admin = message.from_user.id in ADMIN_IDS
        is_approved = 1 if is_admin else 0

        await add_costume(
            category="videographer",
            title=data['title'],
            description=data['description'],
            price="",
            size="",
            city="",
            contact=data['contact'],
            photo_file_id=data.get('photo'),
            created_by=message.from_user.id,
            is_approved=is_approved
        )

        await state.clear()

        if is_admin:
            await message.answer(
                "✅ <b>Объявление опубликовано!</b>\n\n"
                f"🎥 {data['title']}\n"
                f"📞 {data['contact']}\n\n"
                "Теперь другие пользователи увидят твоё объявление!",
                reply_markup=main_menu,
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "✅ <b>Объявление отправлено на модерацию!</b>\n\n"
                f"🎥 {data['title']}\n"
                f"📞 {data['contact']}\n\n"
                "Администратор проверит и опубликует.",
                reply_markup=main_menu,
                parse_mode="HTML"
            )

    @dp.callback_query(F.data == "videographer_admin")
    async def videographer_admin_panel(callback: types.CallbackQuery):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("⛔ Доступ запрещён.", show_alert=True)
            return

        await callback.answer()

        # Получаем одобренные и на модерации
        all_videographers = await get_costumes_by_category("videographer")
        pending = await get_pending_costumes()
        pending_videographers = [v for v in pending if v.get('category') == 'videographer']

        if not all_videographers and not pending_videographers:
            await callback.message.edit_text(
                "⚙️ <b>Управление видеографами</b>\n\n"
                "Пока нет объявлений.",
                reply_markup=None,
                parse_mode="HTML"
            )
            return

        # Одобренные
        if all_videographers:
            text = "✅ <b>Опубликованные:</b>\n\n"
            for i, v in enumerate(all_videographers, 1):
                text += (
                    f"<b>{i}. {v['title']}</b>\n"
                    f"📞 {v['contact']}\n"
                    f"🎬 Работы: {v['description']}\n\n"
                )
            await callback.message.answer(text, parse_mode="HTML")

            for v in all_videographers:
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text=f"🗑️ Удалить", callback_data=f"delete_costume_{v['id']}")]
                ])
                await callback.message.answer(
                    f"Удалить: <b>{v['title']}</b>",
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )

        # На модерации
        if pending_videographers:
            text = "⏳ <b>На модерации:</b>\n\n"
            for i, v in enumerate(pending_videographers, 1):
                text += (
                    f"<b>{i}. {v['title']}</b>\n"
                    f"📞 {v['contact']}\n"
                    f"🎬 Работы: {v['description']}\n\n"
                )
            await callback.message.answer(text, parse_mode="HTML")

            for v in pending_videographers:
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_costume_{v['id']}")],
                    [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"reject_costume_{v['id']}")]
                ])
                await callback.message.answer(
                    f"Модерация: <b>{v['title']}</b>",
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )

    # ===== ПРОЕКТЫ =====
    PROJECT_KINDS = {
        "search": "🔎 Ищу танцора в кавер",
        "profile": "📋 Анкета танцора"
    }

    @dp.message(F.text == "❄️ Проекты")
    async def projects_handler(message: types.Message, state: FSMContext):
        await state.clear()
        is_admin = message.from_user.id in ADMIN_IDS

        buttons = [
            [InlineKeyboardButton(text="🔎 Ищу танцора в кавер", callback_data="proj_page_search_0")],
            [InlineKeyboardButton(text="📋 Анкеты танцоров", callback_data="proj_page_profile_0")],
            [InlineKeyboardButton(text="➕ Подать объявление", callback_data="project_add")],
        ]
        if is_admin:
            buttons.append([InlineKeyboardButton(text="⚙️ Модерация проектов", callback_data="project_admin_panel")])

        await message.answer(
            "❄️ <b>Проекты</b>\n\n"
            "Собери команду для кавера!\n\n"
            "• 🔎 Ищу танцора — объявления от тех, кто собирает состав\n"
            "• 📋 Анкеты танцоров — люди, которые ищут кавер\n\n"
            "Объявления листаются кнопками ◀️ ▶️ 👇",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
            parse_mode="HTML"
        )

    @dp.callback_query(F.data.startswith("proj_page_"))
    async def show_projects_page(callback: types.CallbackQuery):
        await callback.answer()

        parts = callback.data.split("_")
        kind = parts[2]
        index = int(parts[3])

        items = await get_costumes_by_category(kind)

        if not items:
            await callback.message.edit_text(
                f"{PROJECT_KINDS[kind]}\n\n"
                "Пока нет объявлений 😢\n\n"
                "Будешь первым? Нажми ➕ Подать объявление в разделе «❄️ Проекты».",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🏠 Назад", callback_data="proj_back")]
                ])
            )
            return

        if index < 0:
            index = len(items) - 1
        if index >= len(items):
            index = 0

        v = items[index]

        text = (
            f"{PROJECT_KINDS[kind]}\n"
            f"📄 {index + 1} из {len(items)}\n\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"👤 <b>{v['title']}</b>\n\n"
            f"📝 {v['description']}\n\n"
            f"📞 {v['contact']}\n\n"
            f"━━━━━━━━━━━━━━━━━━"
        )

        row_nav = []
        if len(items) > 1:
            row_nav.append(InlineKeyboardButton(text="◀️", callback_data=f"proj_page_{kind}_{index - 1}"))
            row_nav.append(InlineKeyboardButton(text="▶️", callback_data=f"proj_page_{kind}_{index + 1}"))

        buttons = []
        if row_nav:
            buttons.append(row_nav)
        if callback.from_user.id in ADMIN_IDS:
            buttons.append([InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"delete_costume_{v['id']}")])
        buttons.append([InlineKeyboardButton(text="🏠 Назад", callback_data="proj_back")])

        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)

        if v.get('photo_file_id'):
            await callback.message.answer_video(
                v['photo_file_id'],
                caption=text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            await callback.message.delete()
        else:
            await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")

    @dp.callback_query(F.data == "proj_back")
    async def proj_back(callback: types.CallbackQuery):
        await callback.answer()
        await callback.message.delete()
        await projects_handler(callback.message, FSMContext())

    @dp.callback_query(F.data == "project_add")
    async def project_add_start(callback: types.CallbackQuery, state: FSMContext):
        await callback.answer()
        await callback.message.delete()

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔎 Ищу танцора в кавер", callback_data="proj_form_search")],
            [InlineKeyboardButton(text="📋 Я танцор, ищу кавер", callback_data="proj_form_profile")]
        ])

        await callback.message.answer(
            "➕ <b>Подать объявление</b>\n\n"
            "Кто ты?",
            reply_markup=keyboard,
            parse_mode="HTML"
        )

    @dp.callback_query(F.data.startswith("proj_form_"))
    async def project_form_kind(callback: types.CallbackQuery, state: FSMContext):
        await callback.answer()
        kind = callback.data.split("_")[2]
        await state.update_data(kind=kind)
        await callback.message.delete()

        if kind == "search":
            await callback.message.answer(
                "🔎 <b>Ищу танцора в кавер</b>\n\n"
                "1. Напиши заголовок ",
                reply_markup=main_menu,
                parse_mode="HTML"
            )
        else:
            await callback.message.answer(
                "📋 <b>Анкета танцора</b>\n\n"
                "1. Напиши заголовок ",
                reply_markup=main_menu,
                parse_mode="HTML"
            )

        await state.set_state(ProjectForm.title)

    @dp.message(ProjectForm.title)
    async def project_title(message: types.Message, state: FSMContext):
        await state.update_data(title=message.text)
        data = await state.get_data()

        if data.get('kind') == "search":
            await message.answer("2. Опиши кого ищешь ")
        else:
            await message.answer("2. Напиши о себе ")

        await state.set_state(ProjectForm.description)

    @dp.message(ProjectForm.description)
    async def project_description(message: types.Message, state: FSMContext):
        await state.update_data(description=message.text)
        data = await state.get_data()

        if data.get('kind') == "search":
            await message.answer("3. Твой юзернейм для связи ")
            await state.set_state(ProjectForm.contact)
        else:
            await message.answer("3. Отправь 1-2 видео, как ты танцуешь (или напиши '-', если нет)")
            await state.set_state(ProjectForm.video)

    @dp.message(ProjectForm.video)
    async def project_video(message: types.Message, state: FSMContext):
        video_file_id = None
        if message.video:
            video_file_id = message.video.file_id

        await state.update_data(video=video_file_id)
        await message.answer("4. Твой юзернейм для связи ")
        await state.set_state(ProjectForm.contact)

    @dp.message(ProjectForm.contact)
    async def project_contact(message: types.Message, state: FSMContext):
        await state.update_data(contact=message.text)
        data = await state.get_data()

        is_admin = message.from_user.id in ADMIN_IDS

        await add_costume(
            category=data['kind'],
            title=data['title'],
            description=data['description'],
            price="",
            size="",
            city="",
            contact=data['contact'],
            photo_file_id=data.get('video'),
            created_by=message.from_user.id,
            is_approved=1 if is_admin else 0
        )

        await state.clear()

        if is_admin:
            await message.answer(
                "✅ <b>Объявление опубликовано!</b>\n\n"
                f"👤 {data['title']}\n\n"
                "Теперь другие пользователи увидят твоё объявление!",
                reply_markup=main_menu,
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "✅ <b>Объявление отправлено на модерацию!</b>\n\n"
                f"👤 {data['title']}\n\n"
                "Администратор проверит и опубликует.",
                reply_markup=main_menu,
                parse_mode="HTML"
            )

    @dp.message(F.text == "⚙️ Модерация проектов")
    async def project_admin_panel(message: types.Message):
        if message.from_user.id not in ADMIN_IDS:
            await message.answer("⛔ Доступ запрещён.")
            return

        pending = await get_pending_costumes()
        projects = [p for p in pending if p.get('category') in ("search", "profile")]

        if not projects:
            await message.answer("✅ Нет проектов на модерацию.", reply_markup=admin_menu)
            return

        await message.answer(f"❄️ <b>На модерации:</b> {len(projects)}", parse_mode="HTML")

        for p in projects:
            kind_text = "🔎 Ищу танцора" if p['category'] == 'search' else "📋 Анкета танцора"

            text = (
                f"{kind_text}\n\n"
                f"👤 <b>{p['title']}</b>\n\n"
                f"📝 {p['description']}\n\n"
                f"📞 {p['contact']}"
            )

            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_costume_{p['id']}")],
                [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"reject_costume_{p['id']}")]
            ])

            if p.get('photo_file_id'):
                await message.answer_video(p['photo_file_id'], caption=text, reply_markup=keyboard, parse_mode="HTML")
            else:
                await message.answer(text, reply_markup=keyboard, parse_mode="HTML")

    print("Бот запущен и ожидает сообщения...")
    await add_privacy_columns()
    await add_extra_profile_columns()
    await dp.start_polling(bot)


if __name__ == "__main__":
    keep_alive()
    asyncio.run(main())
