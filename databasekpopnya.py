#тут создала для регистрации пользователя
import aiosqlite

DB_NAME = "kpopnya.db"


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                role TEXT DEFAULT 'user',
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def add_user(telegram_id, username):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (telegram_id, username) VALUES (?, ?)",
            (telegram_id, username)
        )
        await db.commit()


#тут для кнопки мой профиль бд
async def create_profile_table():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS dance_profiles (
                telegram_id INTEGER PRIMARY KEY,
                name TEXT,
                experience TEXT,
                age TEXT
            )
        """)
        await db.commit()


async def save_profile(telegram_id, name, experience, age):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR REPLACE INTO dance_profiles (telegram_id, name, experience, age) VALUES (?, ?, ?, ?)",
            (telegram_id, name, experience, age)
        )
        await db.commit()


async def get_profile(telegram_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            """
            SELECT name, experience, age
            FROM dance_profiles
            WHERE telegram_id = ?
            """,
            (telegram_id,)
        )
        profile = await cursor.fetchone()
        return profile


async def delete_profile(telegram_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM dance_profiles WHERE telegram_id = ?",
            (telegram_id,)
        )
        await db.commit()


async def get_statistics():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users"
        )
        total_users = (await cursor.fetchone())[0]

        cursor = await db.execute(
            "SELECT COUNT(*) FROM dance_profiles"
        )
        total_profiles = (await cursor.fetchone())[0]

        return {
            "users": total_users,
            "profiles": total_profiles,
            "without_profiles": total_users - total_profiles
        }


async def get_all_users():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            SELECT
                users.telegram_id,
                users.username,
                users.registered_at,
                dance_profiles.name,
                dance_profiles.experience,
                dance_profiles.age
            FROM users
            LEFT JOIN dance_profiles
            ON users.telegram_id = dance_profiles.telegram_id
            ORDER BY users.registered_at DESC
        """)

        return await cursor.fetchall()


async def add_privacy_columns():
    async with aiosqlite.connect(DB_NAME) as db:
        try:
            await db.execute("ALTER TABLE dance_profiles ADD COLUMN hide_age INTEGER DEFAULT 1")
            await db.execute("ALTER TABLE dance_profiles ADD COLUMN visibility_socials INTEGER DEFAULT 0")
            await db.commit()
        except Exception:
            pass

async def get_profile_full(telegram_id):
    """Возвращает профиль как словарь со всеми полями"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM dance_profiles WHERE telegram_id = ?",
            (telegram_id,)
        )
        profile = await cursor.fetchone()
        return dict(profile) if profile else None


async def toggle_hide_age(telegram_id):
    """Переключает видимость возраста: было скрыто -> стало видно, и наоборот"""
    async with aiosqlite.connect(DB_NAME) as db:
        # Сначала узнаём текущее значение
        cursor = await db.execute(
            "SELECT hide_age FROM dance_profiles WHERE telegram_id = ?",
            (telegram_id,)
        )
        row = await cursor.fetchone()
        current_value = row[0] if row else 1


        new_value = 0 if current_value == 1 else 1

        await db.execute(
            "UPDATE dance_profiles SET hide_age = ? WHERE telegram_id = ?",
            (new_value, telegram_id)
        )
        await db.commit()

        return new_value


async def toggle_visibility_socials(telegram_id):
    """Переключает видимость соцсетей"""
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT visibility_socials FROM dance_profiles WHERE telegram_id = ?",
            (telegram_id,)
        )
        row = await cursor.fetchone()
        current_value = row[0] if row else 0

        # Переключаем: если было 0 (скрыты), станет 1 (видны), и наоборот
        new_value = 1 if current_value == 0 else 0

        await db.execute(
            "UPDATE dance_profiles SET visibility_socials = ? WHERE telegram_id = ?",
            (new_value, telegram_id)
        )
        await db.commit()

        return new_value

async def add_extra_profile_columns():
    """Добавляет колонки для описания и соцсетей, если их нет"""
    async with aiosqlite.connect(DB_NAME) as db:
        try:
            await db.execute("ALTER TABLE dance_profiles ADD COLUMN description TEXT")
            await db.execute("ALTER TABLE dance_profiles ADD COLUMN social_links TEXT")
            await db.commit()
        except Exception:
            pass


async def update_profile_field(telegram_id, field, value):
    """Обновляет одно поле в профиле"""
    allowed_fields = ['name', 'experience', 'age', 'description', 'social_links']

    if field not in allowed_fields:
        return False

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            f"UPDATE dance_profiles SET {field} = ? WHERE telegram_id = ?",
            (value, telegram_id)
        )
        await db.commit()
    return True

async def create_events_table():
    """Создаёт таблицу для мероприятий"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                event_date TEXT NOT NULL,
                address TEXT,
                organizer TEXT,
                contact TEXT,
                photo_file_id TEXT,
                created_by INTEGER,
                is_approved INTEGER DEFAULT 1
            )
        """)
        await db.commit()

async def add_event(title, description, event_date, address, organizer, contact, photo_file_id, created_by):
    """Добавляет новое мероприятие"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO events (title, description, event_date, address, organizer, contact, photo_file_id, created_by, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, (title, description, event_date, address, organizer, contact, photo_file_id, created_by))
        await db.commit()

async def get_all_events():
    """Получает список всех мероприятий (от новых к старым)"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM events WHERE is_approved = 1 ORDER BY id DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def create_halls_table():
    """Создаёт таблицу для залов"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS halls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT NOT NULL,
                price TEXT,
                size TEXT,
                description TEXT,
                contact TEXT,
                photo_file_id TEXT,
                created_by INTEGER,
                is_approved INTEGER DEFAULT 0
            )
        """)
        await db.commit()

async def add_hall(name, address, price, size, description, contact, photo_file_id, created_by, is_approved=0):
    """Добавляет новый зал"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO halls (name, address, price, size, description, contact, photo_file_id, created_by, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, address, price, size, description, contact, photo_file_id, created_by, is_approved))
        await db.commit()

async def get_all_halls():
    """Получает список одобренных залов"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM halls WHERE is_approved = 1 ORDER BY id DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def get_pending_halls():
    """Получает список залов на модерацию"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM halls WHERE is_approved = 0 ORDER BY id DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def approve_hall(hall_id):
    """Одобряет зал"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE halls SET is_approved = 1 WHERE id = ?", (hall_id,))
        await db.commit()

async def reject_hall(hall_id):
    """Отклоняет зал"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM halls WHERE id = ?", (hall_id,))
        await db.commit()

async def delete_hall(hall_id):
    """Удаляет зал по ID"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM halls WHERE id = ?", (hall_id,))
        await db.commit()

async def get_hall_by_id(hall_id):
    """Получает зал по ID"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM halls WHERE id = ?", (hall_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None

async def add_halls_approval_column():
    """Добавляет колонку is_approved в таблицу halls, если её нет"""
    async with aiosqlite.connect(DB_NAME) as db:
        try:
            await db.execute("ALTER TABLE halls ADD COLUMN is_approved INTEGER DEFAULT 0")
            await db.commit()
        except Exception:
            pass

async def create_costumes_table():
    """Создаёт таблицу для костюмов и пошива"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS costumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                price TEXT,
                size TEXT,
                city TEXT,
                contact TEXT,
                photo_file_id TEXT,
                created_by INTEGER,
                is_approved INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()

async def add_costume(category, title, description, price, size, city, contact, photo_file_id, created_by, is_approved=0):
    """Добавляет новое объявление о костюме"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO costumes (category, title, description, price, size, city, contact, photo_file_id, created_by, is_approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (category, title, description, price, size, city, contact, photo_file_id, created_by, is_approved))
        await db.commit()

async def get_all_costumes():
    """Получает список всех одобренных объявлений"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM costumes WHERE is_approved = 1 ORDER BY id DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def get_costumes_by_category(category):
    """Получает объявления по категории"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM costumes WHERE is_approved = 1 AND category = ? ORDER BY id DESC", (category,))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def get_pending_costumes():
    """Получает объявления на модерацию"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM costumes WHERE is_approved = 0 ORDER BY id DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def approve_costume(costume_id):
    """Одобряет объявление"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE costumes SET is_approved = 1 WHERE id = ?", (costume_id,))
        await db.commit()

async def reject_costume(costume_id):
    """Отклоняет объявление"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM costumes WHERE id = ?", (costume_id,))
        await db.commit()

async def delete_costume(costume_id):
    """Удаляет объявление по ID"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM costumes WHERE id = ?", (costume_id,))
        await db.commit()

async def get_costume_by_id(costume_id):
    """Получает объявление по ID"""
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM costumes WHERE id = ?", (costume_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None