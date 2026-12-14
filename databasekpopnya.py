import os
import inspect
from libsql_client import libsql_client

_client = None


async def get_client():
    global _client
    if _client is None:
        url = os.getenv("TURSO_DATABASE_URL")
        token = os.getenv("TURSO_AUTH_TOKEN")
        if not url:
            raise RuntimeError("Не задана переменная TURSO_DATABASE_URL")
        c = libsql_client.create_client(url=url, auth_token=token)
        if inspect.isawaitable(c):
            c = await c
        _client = c
    return _client


def _row_to_dict(columns, row):
    return {columns[i]: row[i] for i in range(len(columns))}


async def init_db():
    client = await get_client()
    await client.execute("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            username TEXT,
            role TEXT DEFAULT 'user',
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


async def add_user(telegram_id, username):
    client = await get_client()
    await client.execute(
        "INSERT OR IGNORE INTO users (telegram_id, username) VALUES (?, ?)",
        [telegram_id, username]
    )


async def create_profile_table():
    client = await get_client()
    await client.execute("""
        CREATE TABLE IF NOT EXISTS dance_profiles (
            telegram_id INTEGER PRIMARY KEY,
            name TEXT,
            experience TEXT,
            age TEXT
        )
    """)


async def save_profile(telegram_id, name, experience, age):
    client = await get_client()
    await client.execute(
        "INSERT OR REPLACE INTO dance_profiles (telegram_id, name, experience, age) VALUES (?, ?, ?, ?)",
        [telegram_id, name, experience, age]
    )


async def get_profile(telegram_id):
    client = await get_client()
    rs = await client.execute(
        "SELECT name, experience, age FROM dance_profiles WHERE telegram_id = ?",
        [telegram_id]
    )
    return tuple(rs.rows[0]) if rs.rows else None


async def delete_profile(telegram_id):
    client = await get_client()
    await client.execute(
        "DELETE FROM dance_profiles WHERE telegram_id = ?",
        [telegram_id]
    )


async def get_statistics():
    client = await get_client()
    rs1 = await client.execute("SELECT COUNT(*) FROM users")
    total_users = rs1.rows[0][0]

    rs2 = await client.execute("SELECT COUNT(*) FROM dance_profiles")
    total_profiles = rs2.rows[0][0]

    return {
        "users": total_users,
        "profiles": total_profiles,
        "without_profiles": total_users - total_profiles
    }


async def get_all_users():
    client = await get_client()
    rs = await client.execute("""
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
    return [tuple(row) for row in rs.rows]


async def add_privacy_columns():
    client = await get_client()
    try:
        await client.execute("ALTER TABLE dance_profiles ADD COLUMN hide_age INTEGER DEFAULT 1")
        await client.execute("ALTER TABLE dance_profiles ADD COLUMN visibility_socials INTEGER DEFAULT 0")
    except Exception:
        pass


async def get_profile_full(telegram_id):
    client = await get_client()
    rs = await client.execute(
        "SELECT * FROM dance_profiles WHERE telegram_id = ?",
        [telegram_id]
    )
    if not rs.rows:
        return None
    return _row_to_dict(rs.columns, rs.rows[0])


async def toggle_hide_age(telegram_id):
    client = await get_client()
    rs = await client.execute(
        "SELECT hide_age FROM dance_profiles WHERE telegram_id = ?",
        [telegram_id]
    )
    current_value = rs.rows[0][0] if rs.rows else 1
    new_value = 0 if current_value == 1 else 1

    await client.execute(
        "UPDATE dance_profiles SET hide_age = ? WHERE telegram_id = ?",
        [new_value, telegram_id]
    )
    return new_value


async def toggle_visibility_socials(telegram_id):
    client = await get_client()
    rs = await client.execute(
        "SELECT visibility_socials FROM dance_profiles WHERE telegram_id = ?",
        [telegram_id]
    )
    current_value = rs.rows[0][0] if rs.rows else 0
    new_value = 1 if current_value == 0 else 0

    await client.execute(
        "UPDATE dance_profiles SET visibility_socials = ? WHERE telegram_id = ?",
        [new_value, telegram_id]
    )
    return new_value


async def add_extra_profile_columns():
    client = await get_client()
    try:
        await client.execute("ALTER TABLE dance_profiles ADD COLUMN description TEXT")
        await client.execute("ALTER TABLE dance_profiles ADD COLUMN social_links TEXT")
    except Exception:
        pass


async def update_profile_field(telegram_id, field, value):
    allowed_fields = ['name', 'experience', 'age', 'description', 'social_links']
    if field not in allowed_fields:
        return False

    client = await get_client()
    await client.execute(
        f"UPDATE dance_profiles SET {field} = ? WHERE telegram_id = ?",
        [value, telegram_id]
    )
    return True


async def create_events_table():
    client = await get_client()
    await client.execute("""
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


async def add_event(title, description, event_date, address, organizer, contact, photo_file_id, created_by):
    client = await get_client()
    await client.execute("""
        INSERT INTO events (title, description, event_date, address, organizer, contact, photo_file_id, created_by, is_approved)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
    """, [title, description, event_date, address, organizer, contact, photo_file_id, created_by])


async def get_all_events():
    client = await get_client()
    rs = await client.execute("SELECT * FROM events WHERE is_approved = 1 ORDER BY id DESC")
    return [_row_to_dict(rs.columns, row) for row in rs.rows]


async def create_halls_table():
    client = await get_client()
    await client.execute("""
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


async def add_hall(name, address, price, size, description, contact, photo_file_id, created_by, is_approved=0):
    client = await get_client()
    await client.execute("""
        INSERT INTO halls (name, address, price, size, description, contact, photo_file_id, created_by, is_approved)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [name, address, price, size, description, contact, photo_file_id, created_by, is_approved])


async def get_all_halls():
    client = await get_client()
    rs = await client.execute("SELECT * FROM halls WHERE is_approved = 1 ORDER BY id DESC")
    return [_row_to_dict(rs.columns, row) for row in rs.rows]


async def get_pending_halls():
    client = await get_client()
    rs = await client.execute("SELECT * FROM halls WHERE is_approved = 0 ORDER BY id DESC")
    return [_row_to_dict(rs.columns, row) for row in rs.rows]


async def approve_hall(hall_id):
    client = await get_client()
    await client.execute("UPDATE halls SET is_approved = 1 WHERE id = ?", [hall_id])


async def reject_hall(hall_id):
    client = await get_client()
    await client.execute("DELETE FROM halls WHERE id = ?", [hall_id])


async def delete_hall(hall_id):
    client = await get_client()
    await client.execute("DELETE FROM halls WHERE id = ?", [hall_id])


async def get_hall_by_id(hall_id):
    client = await get_client()
    rs = await client.execute("SELECT * FROM halls WHERE id = ?", [hall_id])
    if not rs.rows:
        return None
    return _row_to_dict(rs.columns, rs.rows[0])


async def add_halls_approval_column():
    client = await get_client()
    try:
        await client.execute("ALTER TABLE halls ADD COLUMN is_approved INTEGER DEFAULT 0")
    except Exception:
        pass


async def create_costumes_table():
    client = await get_client()
    await client.execute("""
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


async def add_costume(category, title, description, price, size, city, contact, photo_file_id, created_by, is_approved=0):
    client = await get_client()
    await client.execute("""
        INSERT INTO costumes (category, title, description, price, size, city, contact, photo_file_id, created_by, is_approved)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [category, title, description, price, size, city, contact, photo_file_id, created_by, is_approved])


async def get_all_costumes():
    client = await get_client()
    rs = await client.execute("SELECT * FROM costumes WHERE is_approved = 1 ORDER BY id DESC")
    return [_row_to_dict(rs.columns, row) for row in rs.rows]


async def get_costumes_by_category(category):
    client = await get_client()
    rs = await client.execute(
        "SELECT * FROM costumes WHERE is_approved = 1 AND category = ? ORDER BY id DESC",
        [category]
    )
    return [_row_to_dict(rs.columns, row) for row in rs.rows]


async def get_pending_costumes():
    client = await get_client()
    rs = await client.execute("SELECT * FROM costumes WHERE is_approved = 0 ORDER BY id DESC")
    return [_row_to_dict(rs.columns, row) for row in rs.rows]


async def approve_costume(costume_id):
    client = await get_client()
    await client.execute("UPDATE costumes SET is_approved = 1 WHERE id = ?", [costume_id])


async def reject_costume(costume_id):
    client = await get_client()
    await client.execute("DELETE FROM costumes WHERE id = ?", [costume_id])


async def delete_costume(costume_id):
    client = await get_client()
    await client.execute("DELETE FROM costumes WHERE id = ?", [costume_id])


async def get_costume_by_id(costume_id):
    client = await get_client()
    rs = await client.execute("SELECT * FROM costumes WHERE id = ?", [costume_id])
    if not rs.rows:
        return None
    return _row_to_dict(rs.columns, rs.rows[0])
