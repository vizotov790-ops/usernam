import os
import aiosqlite

_db: aiosqlite.Connection | None = None


async def connect(path: str = "data/usernamehunter.db"):
    global _db

    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    _db = await aiosqlite.connect(path)
    _db.row_factory = aiosqlite.Row

    await _db.execute("PRAGMA journal_mode=WAL")
    await _db.execute("PRAGMA foreign_keys=ON")

    await _db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_seen TEXT DEFAULT CURRENT_TIMESTAMP,
            last_seen TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS favorites (
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, username),
            FOREIGN KEY (user_id)
                REFERENCES users(user_id)
                ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS favorites_user_created_idx
        ON favorites(user_id, created_at DESC);
    """)

    await _db.commit()


async def close():
    global _db

    if _db:
        await _db.close()
        _db = None


async def touch_user(user_id: int):
    await _db.execute("""
        INSERT INTO users(user_id)
        VALUES(?)
        ON CONFLICT(user_id)
        DO UPDATE SET last_seen=CURRENT_TIMESTAMP
    """, (user_id,))

    await _db.commit()


async def add_favorite(user_id: int, username: str) -> bool:
    await _db.execute(
        "INSERT OR IGNORE INTO users(user_id) VALUES(?)",
        (user_id,)
    )

    cursor = await _db.execute("""
        INSERT OR IGNORE INTO favorites(user_id, username)
        VALUES(?, ?)
    """, (user_id, username.lower()))

    await _db.commit()

    return cursor.rowcount > 0


async def remove_favorite(user_id: int, username: str):
    await _db.execute("""
        DELETE FROM favorites
        WHERE user_id=? AND username=?
    """, (user_id, username.lower()))

    await _db.commit()


async def get_favorites(
    user_id: int,
    limit: int = 30
) -> list[str]:
    cursor = await _db.execute("""
        SELECT username
        FROM favorites
        WHERE user_id=?
        ORDER BY created_at DESC
        LIMIT ?
    """, (user_id, limit))

    rows = await cursor.fetchall()

    return [row["username"] for row in rows]


async def stats() -> tuple[int, int]:
    users = await _db.execute(
        "SELECT COUNT(*) FROM users"
    )
    favorites = await _db.execute(
        "SELECT COUNT(*) FROM favorites"
    )

    user_count = (await users.fetchone())[0]
    favorite_count = (await favorites.fetchone())[0]

    return user_count, favorite_count
