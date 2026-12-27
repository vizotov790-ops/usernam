
import logging

from aiogram import Bot, Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from app.generator import generate
from app.keyboards import (
    main_keyboard,
    result_keyboard,
    styles_keyboard,
    settings_keyboard,
    favorites_keyboard,
)

logger = logging.getLogger(__name__)
router = Router()

# Настройки пользователей хранятся в памяти процесса.
# После перезапуска бота они сбрасываются.
USER_PREFS = {}


def get_preferences(user_id: int) -> dict:
    if user_id not in USER_PREFS:
        USER_PREFS[user_id] = {
            "min_length": 5,
            "max_length": 15,
            "style": "random",
        }

    return USER_PREFS[user_id]


HELP_TEXT = (
    "🔎 <b>USERNAME HUNTER PRO 2.3</b>\n\n"
    "Бот генерирует идеи для Telegram-ников.\n\n"
    "Команды:\n"
    "/start — главное меню\n"
    "/search — обычная генерация\n"
    "/elite — короткие варианты\n"
    "/favorites — избранное\n"
    "/history — история\n"
    "/styles — стили генерации\n"
    "/help — помощь\n\n"
    "Важно: бот генерирует идеи, но не проверяет "
    "доступность username в Telegram."
)


async def send_search(
    bot: Bot,
    chat_id: int,
    user_id: int,
    db,
    settings,
    elite: bool = False,
):
    prefs = get_preferences(user_id)

    if elite:
        min_length = 5
        max_length = 6
        style = prefs["style"]
        title = "💎 <b>ELITE USERNAMES</b>"
    else:
        min_length = prefs["min_length"]
        max_length = prefs["max_length"]
        style = prefs["style"]
        title = "🔎 <b>НОВЫЕ USERNAMES</b>"

    candidates = generate(
        amount=settings.batch_size,
        min_length=min_length,
        max_length=max_length,
        style=style,
    )

    if not candidates:
        await bot.send_message(
            chat_id,
            "Не удалось сгенерировать варианты. Попробуй ещё раз.",
            reply_markup=main_keyboard(),
        )
        return

    await bot.send_message(
        chat_id,
        f"{title}\n"
        f"Количество: {len(candidates)}\n"
        f"Стиль: <code>{style}</code>\n\n"
        "Доступность ников не проверена.",
    )

    for candidate in candidates:
        username = candidate.username
        score = candidate.score

        await db.add_history(
            user_id=user_id,
            username=username,
            score=score,
            style=style,
        )

        text = (
            f"👤 <code>@{username}</code>\n"
            f"⭐ Оценка: <b>{score}/100</b>\n"
            f"🎨 Стиль: <code>{style}</code>\n"
            f"🔍 Доступность: не проверена"
        )

        await bot.send_message(
            chat_id,
            text,
            reply_markup=result_keyboard(username, score),
        )


@router.message(Command("start"))
async def start_handler(message: Message):
    get_preferences(message.from_user.id)

    await message.answer(
        "🚀 <b>USERNAME HUNTER PRO 2.3</b>\n\n"
        "Добро пожаловать!\n\n"
        "Я помогу придумать оригинальные "
        "Telegram username.\n\n"
        "Выбери действие в меню:",
        reply_markup=main_keyboard(),
    )


@router.message(Command("help"))
async def help_handler(message: Message):
    await message.answer(
        HELP_TEXT,
        reply_markup=main_keyboard(),
    )


@router.message(Command("search"))
async def search_command(
    message: Message,
    bot: Bot,
    db,
    settings,
):
    await send_search(
        bot=bot,
        chat_id=message.chat.id,
        user_id=message.from_user.id,
        db=db,
        settings=settings,
        elite=False,
    )


@router.message(Command("elite"))
async def elite_command(
    message: Message,
    bot: Bot,
    db,
    settings,
):
    await send_search(
        bot=bot,
        chat_id=message.chat.id,
        user_id=message.from_user.id,
        db=db,
        settings=settings,
        elite=True,
    )


@router.message(Command("favorites"))
async def favorites_command(message: Message, db):
    await show_favorites(
        message.chat.id,
        message.from_user.id,
        message.bot,
        db,
    )


@router.message(Command("history"))
async def history_command(message: Message, db):
    records = await db.get_history(message.from_user.id)

    if not records:
        await message.answer("📭 История пока пустая.")
        return

    lines = ["📜 <b>ИСТОРИЯ ГЕНЕРАЦИИ</b>\n"]

    for item in records[:20]:
        username = item["username"]
        score = item["score"]
        lines.append(
            f"• <code>@{username}</code> — {score}/100"
        )

    await message.answer("\n".join(lines))


@router.message(Command("styles"))
async def styles_command(message: Message):
    await message.answer(
        "🎨 <b>Выбери стиль генерации:</b>",
        reply_markup=styles_keyboard(),
    )


@router.message(Command("stats"))
async def stats_command(message: Message, db, settings):
    if settings.admin_ids:
        if message.from_user.id not in settings.admin_ids:
            await message.answer("⛔ Эта команда доступна администратору.")
            return

    stats = await db.get_stats()

    await message.answer(
        "📊 <b>СТАТИСТИКА</b>\n\n"
        f"👥 Пользователей в истории: {stats.get('users', 0)}\n"
        f"🔎 Всего генераций: {stats.get('history', 0)}\n"
        f"⭐ Избранных ников: {stats.get('favorites', 0)}"
    )


async def show_favorites(
    chat_id: int,
    user_id: int,
    bot: Bot,
    db,
):
    favorites = await db.get_favorites(user_id)

    if not favorites:
        await bot.send_message(
            chat_id,
            "⭐ Избранное пока пустое.",
            reply_markup=main_keyboard(),
        )
        return

    await bot.send_message(
        chat_id,
        "⭐ <b>ТВОЁ ИЗБРАННОЕ</b>",
    )

    for item in favorites:
        username = item["username"]
        score = item["score"]

        await bot.send_message(
            chat_id,
            f"👤 <code>@{username}</code>\n"
            f"⭐ Оценка: {score}/100",
            reply_markup=favorites_keyboard(username),
        )


@router.callback_query()
async def callback_handler(
    callback: CallbackQuery,
    bot: Bot,
    db,
    settings,
):
    data = callback.data or ""
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id if callback.message else None

    if chat_id is None:
        await callback.answer()
        return

    if data == "home":
        await callback.message.answer(
            "🏠 Главное меню",
            reply_markup=main_keyboard(),
        )
        await callback.answer()
        return

    if data == "help":
        await callback.message.answer(
            HELP_TEXT,
            reply_markup=main_keyboard(),
        )
        await callback.answer()
        return

    if data == "search":
        await callback.answer("Генерирую...")
        await send_search(
            bot, chat_id, user_id, db, settings, elite=False
        )
        return

    if data == "elite":
        await callback.answer("Ищу короткие варианты...")
        await send_search(
            bot, chat_id, user_id, db, settings, elite=True
        )
        return

    if data == "favorites":
        await callback.answer()
        await show_favorites(chat_id, user_id, bot, db)
        return

    if data == "history":
        records = await db.get_history(user_id)

        if not records:
            text = "📭 История пока пустая."
        else:
            lines = ["📜 <b>ИСТОРИЯ</b>\n"]
            for item in records[:20]:
                lines.append(
                    f"• <code>@{item['username']}</code> "
                    f"— {item['score']}/100"
                )
            text = "\n".join(lines)

        await callback.message.answer(text)
        await callback.answer()
        return

    if data == "styles":
        await callback.message.answer(
            "🎨 Выбери стиль:",
            reply_markup=styles_keyboard(),
        )
        await callback.answer()
        return

    if data == "settings":
        await callback.message.answer(
            "⚙️ <b>НАСТРОЙКИ</b>\n\n"
            "Выбери диапазон длины username:",
            reply_markup=settings_keyboard(),
        )
        await callback.answer()
        return

    if data.startswith("save:"):
        parts = data.split(":")

        if len(parts) != 3:
            await callback.answer("Некорректные данные.")
            return

        username = parts[1]

        try:
            score = int(parts[2])
        except ValueError:
            await callback.answer("Некорректная оценка.")
            return

        if not username.isalnum() or not 0 <= score <= 100:
            await callback.answer("Некорректный username.")
            return

        added = await db.add_favorite(
            user_id=user_id,
            username=username,
            score=score,
            style=get_preferences(user_id)["style"],
        )

        if added:
            await callback.answer("⭐ Добавлено в избранное!")
        else:
            await callback.answer("Уже есть в избранном.")
        return

    if data.startswith("remove:"):
        username = data.split(":", 1)[1]

        await db.remove_favorite(
            user_id=user_id,
            username=username,
        )

        await callback.answer("Удалено из избранного.")

        try:
            await callback.message.delete()
        except Exception:
            logger.exception("Could not delete favorite message")

        return

    if data.startswith("style:"):
        style = data.split(":", 1)[1]

        allowed_styles = {
            "random",
            "minimal",
            "cyber",
            "luxury",
            "dark",
            "soft",
            "gaming",
            "tech",
            "classic",
            "creative",
            "short",
        }

        if style not in allowed_styles:
            await callback.answer("Неизвестный стиль.")
            return

        get_preferences(user_id)["style"] = style

        await callback.message.answer(
            f"✅ Стиль установлен: <code>{style}</code>",
            reply_markup=main_keyboard(),
        )
        await callback.answer()
        return

    if data.startswith("length:"):
        parts = data.split(":")

        if len(parts) != 3:
            await callback.answer("Некорректные настройки.")
            return

        try:
            min_length = int(parts[1])
            max_length = int(parts[2])
        except ValueError:
            await callback.answer("Некорректная длина.")
            return

        if not (3 <= min_length <= max_length <= 32):
            await callback.answer("Недопустимый диапазон.")
            return

        prefs = get_preferences(user_id)
        prefs["min_length"] = min_length
        prefs["max_length"] = max_length

        await callback.message.answer(
            f"✅ Длина установлена: "
            f"{min_length}–{max_length} символов.",
            reply_markup=main_keyboard(),
        )
        await callback.answer()
        return

    await callback.answer("Неизвестное действие.")
