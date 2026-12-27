
import logging
import secrets
from contextlib import asynccontextmanager

from aiogram import Bot, Dispatcher
from aiogram.types import Update
from fastapi import FastAPI, HTTPException, Request

from app.bot import router
from app.config import settings
from app.db import Database


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    db = Database(settings.database_path)

    await db.connect()

    dp.include_router(router)

    app.state.bot = bot
    app.state.dp = dp
    app.state.db = db

    if settings.render_external_url:
        webhook_url = (
            settings.render_external_url
            + settings.webhook_path
        )

        await bot.set_webhook(
            url=webhook_url,
            secret_token=settings.webhook_secret,
            drop_pending_updates=False,
        )

        logger.info("Telegram webhook configured")
    else:
        logger.warning(
            "RENDER_EXTERNAL_URL is missing. "
            "Telegram webhook was not configured."
        )

    logger.info("USERNAME HUNTER PRO 2.3 started")

    try:
        yield
    finally:
        try:
            await bot.session.close()
        finally:
            await db.close()

        logger.info("Application stopped")


app = FastAPI(
    title="USERNAME HUNTER PRO",
    version="2.3.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    return {
        "name": "USERNAME HUNTER PRO",
        "version": "2.3.0",
        "status": "online",
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "version": "2.3.0",
    }


@app.post(settings.webhook_path)
async def telegram_webhook(request: Request):
    bot: Bot = request.app.state.bot
    dp: Dispatcher = request.app.state.dp
    db: Database = request.app.state.db

    received_secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token",
        "",
    )

    if not secrets.compare_digest(
        received_secret,
        settings.webhook_secret,
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid webhook secret",
        )

    try:
        payload = await request.json()
        update = Update.model_validate(
            payload,
            context={"bot": bot},
        )

        await dp.feed_update(
            bot,
            update,
            db=db,
            settings=settings,
        )

    except Exception:
        logger.exception("Webhook processing failed")
        raise HTTPException(
            status_code=500,
            detail="Update processing failed",
        )

    return {"ok": True}
