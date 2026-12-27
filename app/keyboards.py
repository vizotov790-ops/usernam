
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)


def main_keyboard():
    """Главное меню."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔎 Обычный поиск",
                    callback_data="search",
                ),
                InlineKeyboardButton(
                    text="💎 ELITE SHORT",
                    callback_data="elite",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="⭐ Избранное",
                    callback_data="favorites",
                ),
                InlineKeyboardButton(
                    text="📜 История",
                    callback_data="history",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🎨 Стили",
                    callback_data="styles",
                ),
                InlineKeyboardButton(
                    text="⚙️ Настройки",
                    callback_data="settings",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="ℹ️ Помощь",
                    callback_data="help",
                ),
            ],
        ]
    )


def result_keyboard(username: str, score: int):
    """Кнопки под найденным кандидатом."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⭐ В избранное",
                    callback_data=f"save:{username}:{score}",
                ),
                InlineKeyboardButton(
                    text="🔗 Открыть",
                    url=f"https://t.me/{username}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔄 Новый поиск",
                    callback_data="search",
                ),
                InlineKeyboardButton(
                    text="💎 Elite Short",
                    callback_data="elite",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🏠 Главное меню",
                    callback_data="home",
                ),
            ],
        ]
    )


def styles_keyboard():
    """Выбор стиля генерации."""

    styles = [
        ("💎 Luxury", "luxury"),
        ("⚪ Minimal", "minimal"),
        ("⚡ Cyber", "cyber"),
        ("🌑 Dark", "dark"),
        ("☁️ Soft", "soft"),
        ("💠 Rare", "rare"),
        ("🌀 Abstract", "abstract"),
        ("🏷 Brand", "brand"),
        ("🚀 Futuristic", "future"),
        ("🌿 Organic", "organic"),
        ("◼️ Mono", "mono"),
    ]

    rows = []

    for index in range(0, len(styles), 2):
        pair = styles[index:index + 2]

        rows.append([
            InlineKeyboardButton(
                text=name,
                callback_data=f"style:{code}",
            )
            for name, code in pair
        ])

    rows.append([
        InlineKeyboardButton(
            text="🏠 Главное меню",
            callback_data="home",
        )
    ])

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


def settings_keyboard():
    """Меню настроек поиска."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="5–6 символов",
                    callback_data="length:5:6",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="7–10 символов",
                    callback_data="length:7:10",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="11–15 символов",
                    callback_data="length:11:15",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="5–15 символов",
                    callback_data="length:5:15",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🏠 Главное меню",
                    callback_data="home",
                ),
            ],
        ]
    )


def favorites_keyboard(username: str):
    """Управление сохранённым кандидатом."""

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🗑 Удалить из избранного",
                    callback_data=f"remove:{username}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔗 Открыть в Telegram",
                    url=f"https://t.me/{username}",
                ),
            ],
        ]
    )
