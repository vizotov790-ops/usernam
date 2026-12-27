from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from app.generator import LABELS

def home_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✦ 5 LETTERS", callback_data="length:5"),
            InlineKeyboardButton(text="✦ 6 LETTERS", callback_data="length:6")
        ],
        [
            InlineKeyboardButton(
                text="💎 PREMIUM COLLECTION",
                callback_data="premium"
            )
        ],
        [
            InlineKeyboardButton(
                text="❤️ ИЗБРАННОЕ",
                callback_data="favorites:0"
            )
        ],
        [
            InlineKeyboardButton(
                text="ℹ️ КАК РАБОТАЕТ ПРОВЕРКА",
                callback_data="about"
            )
        ],
    ])

def categories_keyboard(length: int):
    keys = list(LABELS)
    rows = []

    for i in range(0, len(keys), 2):
        rows.append([
            InlineKeyboardButton(
                text=LABELS[k],
                callback_data=f"category:{length}:{k}"
            )
            for k in keys[i:i+2]
        ])

    rows.append([
        InlineKeyboardButton(text="‹ В МЕНЮ", callback_data="home")
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)

def names_keyboard(names: list[str], length: int, category: str):
    rows = []

    for i in range(0, len(names), 2):
        rows.append([
            InlineKeyboardButton(
                text=f"♡ @{name}",
                callback_data=f"save:{name}"
            )
            for name in names[i:i+2]
        ])

    rows += [
        [
            InlineKeyboardButton(
                text="↻ ЕЩЁ ИМЕНА",
                callback_data=f"category:{length}:{category}"
            )
        ],
        [
            InlineKeyboardButton(
                text="‹ КАТЕГОРИИ",
                callback_data=f"length:{length}"
            ),
            InlineKeyboardButton(
                text="⌂ МЕНЮ",
                callback_data="home"
            )
        ],
    ]

    return InlineKeyboardMarkup(inline_keyboard=rows)

def favorites_keyboard(names: list[str], page: int):
    rows = [
        [
            InlineKeyboardButton(
                text=f"✕ @{n}",
                callback_data=f"remove:{n}"
            )
        ]
        for n in names
    ]

    nav = []

    if page > 0:
        nav.append(
            InlineKeyboardButton(
                text="‹ НАЗАД",
                callback_data=f"favorites:{page-1}"
            )
        )

    if len(names) == 10:
        nav.append(
            InlineKeyboardButton(
                text="ДАЛЕЕ ›",
                callback_data=f"favorites:{page+1}"
            )
        )

    if nav:
        rows.append(nav)

    rows.append([
        InlineKeyboardButton(
            text="⌂ ГЛАВНОЕ МЕНЮ",
            callback_data="home"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)
