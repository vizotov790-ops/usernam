import logging
import time
from collections import defaultdict

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from app.db import (
    touch_user,
    add_favorite,
    remove_favorite,
    get_favorites,
    stats
)
from app.generator import generate, LABELS
from app.keyboards import (
    home_keyboard,
    categories_keyboard,
    names_keyboard,
    favorites_keyboard
)

log = logging.getLogger(__name__)
dp = Dispatcher()
_last_action = defaultdict(float)

HOME = (
    "✦ <b>USERNAME HUNTER PRO</b>\n"
    "<code>PREMIUM USERNAME DISCOVERY</code>\n\n"
    "Находи короткие, редкие и запоминающиеся имена.\n"
    "Выбирай длину и стиль — получай новую подборку.\n\n"
    "<i>Curated names. Clean aesthetic. Dark mode.</i>"
)

def allowed(user_id: int) -> bool:
    now = time.monotonic()

    if now - _last_action[user_id] < 0.65:
        return False

    _last_action[user_id] = now
    return True

async def edit(call: CallbackQuery, text: str, markup=None):
    try:
        await call.message.edit_text(
            text,
            reply_markup=markup,
            disable_web_page_preview=True
        )
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise

@dp.message(CommandStart())
async def start(message: Message):
    await touch_user(message.from_user.id)
    await message.answer(
        HOME,
        reply_markup=home_keyboard(),
        disable_web_page_preview=True
    )

@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "✦ <b>USERNAME HUNTER PRO</b>\n\n"
        "/start — главное меню\n"
        "/check username — проверить публичный чат\n"
        "/help — помощь\n\n"
        "Имена можно сохранять в избранное кнопками под подборками."
    )

@dp.message(Command("check"))
async def check_command(message: Message, bot: Bot):
    parts = (message.text or "").split(maxsplit=1)

    if len(parts) < 2:
        await message.answer(
            "Использование: <code>/check username</code>"
        )
        return

    await check_username(message, bot, parts[1])

@dp.callback_query(F.data == "home")
async def home(call: CallbackQuery):
    await call.answer()
    await edit(call, HOME, home_keyboard())

@dp.callback_query(F.data.startswith("length:"))
async def choose_length(call: CallbackQuery):
    if not allowed(call.from_user.id):
        await call.answer("Подожди немного", show_alert=False)
        return

    length = int(call.data.split(":")[1])

    await call.answer()
    await edit(
        call,
        f"✦ <b>ВЫБЕРИ СТИЛЬ</b>\n\n"
        f"Длина имени: <b>{length} букв</b>\n\n"
        "Какую коллекцию открыть?",
        categories_keyboard(length)
    )

@dp.callback_query(F.data.startswith("category:"))
async def choose_category(call: CallbackQuery):
    if not allowed(call.from_user.id):
        await call.answer("Подожди немного", show_alert=False)
        return

    _, length, style = call.data.split(":")
    n = int(length)

    names = generate(n, style, amount=12)

    text = (
        f"✦ <b>{LABELS[style]}</b>\n"
        f"<code>{n} LETTERS · CURATED SELECTION</code>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        + "\n".join(f"<code>@{x}</code>" for x in names)
        + "\n━━━━━━━━━━━━━━━━━━\n"
        "<i>Нажми на имя ниже, чтобы добавить его в избранное.</i>"
    )

    await call.answer("Подборка готова")
    await edit(
        call,
        text,
        names_keyboard(names, n, style)
    )

@dp.callback_query(F.data == "premium")
async def premium(call: CallbackQuery):
    await call.answer()

    names = [
        "Aurex",
        "Velora",
        "Luxen",
        "Zenvio",
        "Nexora",
        "Auvex",
        "Veyra",
        "Elvion",
        "Orvex",
        "Lunex",
        "Averi",
        "Zoriel"
    ]

    text = (
        "💎 <b>PREMIUM COLLECTION</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        + "\n".join(f"<code>@{x}</code>" for x in names)
        + "\n━━━━━━━━━━━━━━━━━━\n"
        "<i>Редакторская подборка по звучанию. "
        "Доступность и денежная стоимость не подтверждены.</i>"
    )

    await edit(
        call,
        text,
        names_keyboard(names, 6, "luxury")
    )

@dp.callback_query(F.data.startswith("save:"))
async def save(call: CallbackQuery):
    name = call.data.split(":", 1)[1]

    inserted = await add_favorite(
        call.from_user.id,
        name
    )

    await call.answer(
        "Добавлено в избранное ❤️"
        if inserted
        else "Уже в избранном",
        show_alert=False
    )

@dp.callback_query(F.data.startswith("favorites:"))
async def favorites(call: CallbackQuery):
    page = max(0, int(call.data.split(":")[1]))

    all_names = await get_favorites(
        call.from_user.id,
        limit=200
    )

    names = all_names[page * 10:(page + 1) * 10]

    await call.answer()

    if not names:
        await edit(
            call,
            "❤️ <b>ИЗБРАННОЕ</b>\n\n"
            "Здесь пока пусто. Сохрани понравившиеся имена из подборок.",
            home_keyboard()
        )
        return

    text = (
        "❤️ <b>ТВОЁ ИЗБРАННОЕ</b>\n"
        f"<i>Страница {page+1} · {len(all_names)} сохранено</i>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        + "\n".join(f"<code>@{n}</code>" for n in names)
        + "\n━━━━━━━━━━━━━━━━━━\n"
        "<i>Нажми на кнопку имени, чтобы удалить его.</i>"
    )

    await edit(
        call,
        text,
        favorites_keyboard(names, page)
    )

@dp.callback_query(F.data.startswith("remove:"))
async def remove(call: CallbackQuery):
    name = call.data.split(":", 1)[1]

    await remove_favorite(
        call.from_user.id,
        name
    )

    await call.answer(f"@{name} удалён")

    all_names = await get_favorites(
        call.from_user.id,
        limit=200
    )

    names = all_names[:10]

    if not names:
        await edit(
            call,
            "❤️ <b>ИЗБРАННОЕ</b>\n\nЗдесь пока пусто.",
            home_keyboard()
        )
    else:
        text = (
            "❤️ <b>ТВОЁ ИЗБРАННОЕ</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            + "\n".join(f"<code>@{n}</code>" for n in names)
        )

        await edit(
            call,
            text,
            favorites_keyboard(names, 0)
        )

@dp.callback_query(F.data == "about")
async def about(call: CallbackQuery):
    await call.answer()

    text = (
        "ℹ️ <b>ПРОВЕРКА USERNAME</b>\n\n"
        "Команда <code>/check username</code> пытается найти "
        "публичный чат через Telegram Bot API.\n\n"
        "🔴 Если Telegram вернул чат — имя используется.\n"
        "🟡 Если чат не найден или запрос отклонён — статус неизвестен.\n\n"
        "<b>Важно:</b> Bot API не предоставляет универсальную "
        "проверку свободного username для произвольных личных аккаунтов. "
        "Поэтому бот не будет утверждать, что имя свободно, "
        "если это не подтверждено официальным способом.\n\n"
        "Подборка также не является оценкой рыночной стоимости."
    )

    await edit(
        call,
        text,
        home_keyboard()
    )

async def check_username(
    message: Message,
    bot: Bot,
    raw: str
):
    username = raw.strip().removeprefix("@")

    if (
        not (5 <= len(username) <= 32)
        or not username.replace("_", "a").isalnum()
        or not username.isascii()
    ):
        await message.answer(
            "Некорректный формат. Используй 5–32 латинских "
            "символа, цифры или _."
        )
        return

    try:
        await bot.get_chat(f"@{username}")

        await message.answer(
            f"🔴 <b>@{username}</b>\n"
            "Telegram вернул публичный чат — имя используется.\n"
            f'<a href="https://t.me/{username}">Открыть в Telegram</a>'
        )

    except (TelegramBadRequest, TelegramForbiddenError):
        await message.answer(
            f"🟡 <b>@{username}</b>\n"
            "Не удалось подтвердить существование.\n"
            "<b>Статус: НЕ ПРОВЕРЕНО.</b>\n"
            "Это не означает, что имя свободно."
        )

@dp.message(F.text)
async def text_check(message: Message, bot: Bot):
    text = (message.text or "").strip()

    if text.startswith("@"):
        await check_username(message, bot, text)
    else:
        await message.answer(
            "Чтобы проверить имя, отправь его с @ "
            "или используй <code>/check username</code>."
        )

async def admin_stats(
    message: Message,
    admin_ids: set[int]
):
    if message.from_user.id not in admin_ids:
        return

    users, favorites_count = await stats()

    await message.answer(
        f"📊 <b>СТАТИСТИКА</b>\n"
        f"Пользователей: {users}\n"
        f"Избранных имён: {favorites_count}"
    )

def register_admin_command(admin_ids: set[int]):
    async def handler(message: Message):
        await admin_stats(message, admin_ids)

    dp.message.register(
        handler,
        Command("stats")
    )
