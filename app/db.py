import asyncpg

_pool: asyncpg.Pool | None = None

def _normalize_dsn(dsn: str) -> str:
    if dsn.startswith("postgres://"):
        return "postgresql://" + dsn[len("postgres://"):]
    return dsn

async def connect(dsn: str):
    global _pool

    _pool = await asyncpg.create_pool(
        _normalize_dsn(dsn),
        min_size=1,
        max_size=5,
        command_timeout=15
    )

    async with _pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id BIGINT PRIMARY KEY,
                first_seen TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                last_seen TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS favorites (
                user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                username TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                PRIMARY KEY (user_id, username)
            );

            CREATE INDEX IF NOT EXISTS favorites_user_created_idx
            ON favorites(user_id, created_at DESC);
        """)

async def close():
    if _pool:
        await _pool.close()

async def touch_user(user_id: int):
    async with _pool.acquire() as c:
        await c.execute("""
            INSERT INTO users(user_id) VALUES($1)
            ON CONFLICT(user_id) DO UPDATE SET last_seen=NOW()
        """, user_id)

async def add_favorite(user_id: int, username: str) -> bool:
    async with _pool.acquire() as c:
        await c.execute(
            "INSERT INTO users(user_id) VALUES($1) ON CONFLICT DO NOTHING",
            user_id
        )

        result = await c.execute(
            """
            INSERT INTO favorites(user_id, username)
            VALUES($1,$2)
            ON CONFLICT DO NOTHING
            """,
            user_id,
            username.lower()
        )

        return result.endswith("1")

async def remove_favorite(user_id: int, username: str):
    async with _pool.acquire() as c:
        await c.execute(
            "DELETE FROM favorites WHERE user_id=$1 AND username=$2",
            user_id,
            username.lower()
        )

async def get_favorites(user_id: int, limit: int = 30) -> list[str]:
    async with _pool.acquire() as c:
        rows = await c.fetch(
            """
            SELECT username FROM favorites
            WHERE user_id=$1
            ORDER BY created_at DESC
            LIMIT $2
            """,
            user_id,
            limit
        )

        return [r["username"] for r in rows]

async def stats() -> tuple[int, int]:
    async with _pool.acquire() as c:
        users = await c.fetchval("SELECT COUNT(*) FROM users")
        favorites = await c.fetchval("SELECT COUNT(*) FROM favorites")
        return users, favorites
