
import aiosqlite
from pathlib import Path


class Database:
    def __init__(self, path: str):
        self.path = path

    async def connect(self):
        """Создание таблиц при запуске."""

        Path(self.path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        async with aiosqlite.connect(self.path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    username TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    style TEXT NOT NULL DEFAULT 'Abstract',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, username)
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    username TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    style TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_favorites_user
                ON favorites(user_id)
            """)

            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_history_user
                ON history(user_id)
            """)

            await db.commit()

    async def add_favorite(
        self,
        user_id: int,
        username: str,
        score: int,
        style: str = "Abstract",
    ) -> bool:
        """Добавление кандидата в избранное."""

        async with aiosqlite.connect(self.path) as db:
            try:
                await db.execute(
                    """
                    INSERT INTO favorites
                    (user_id, username, score, style)
                    VALUES (?, ?, ?, ?)
                    """,
                    (user_id, username, score, style),
                )

                await db.commit()
                return True

            except aiosqlite.IntegrityError:
                return False

    async def remove_favorite(
        self,
        user_id: int,
        username: str,
    ) -> bool:
        """Удаление из избранного."""

        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                DELETE FROM favorites
                WHERE user_id = ? AND username = ?
                """,
                (user_id, username),
            )

            await db.commit()
            return cursor.rowcount > 0

    async def get_favorites(
        self,
        user_id: int,
        limit: int = 50,
    ) -> list[tuple]:
        """Получение избранных вариантов."""

        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                SELECT username, score, style, created_at
                FROM favorites
                WHERE user_id = ?
                ORDER BY score DESC, id DESC
                LIMIT ?
                """,
                (user_id, limit),
            )

            return await cursor.fetchall()

    async def add_history(
        self,
        user_id: int,
        username: str,
        score: int,
        style: str,
    ):
        """Сохранение результата поиска."""

        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                INSERT INTO history
                (user_id, username, score, style)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, username, score, style),
            )

            await db.commit()

    async def get_history(
        self,
        user_id: int,
        limit: int = 30,
    ) -> list[tuple]:
        """Последние результаты пользователя."""

        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                SELECT username, score, style, created_at
                FROM history
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, limit),
            )

            return await cursor.fetchall()

    async def clear_history(
        self,
        user_id: int,
    ):
        """Очистка истории конкретного пользователя."""

        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                DELETE FROM history
                WHERE user_id = ?
                """,
                (user_id,),
            )

            await db.commit()

    async def get_stats(self) -> dict:
        """Общая статистика для администратора."""

        async with aiosqlite.connect(self.path) as db:
            users = await db.execute(
                """
                SELECT COUNT(DISTINCT user_id)
                FROM history
                """
            )

            searches = await db.execute(
                """
                SELECT COUNT(*)
                FROM history
                """
            )

            favorites = await db.execute(
                """
                SELECT COUNT(*)
                FROM favorites
                """
            )

            return {
                "users": (await users.fetchone())[0],
                "searches": (await searches.fetchone())[0],
                "favorites": (await favorites.fetchone())[0],
            }
