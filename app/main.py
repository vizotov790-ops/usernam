import logging
from contextlib import asynccontextmanager

from aiogram import Bot
from aiogram.types import Update
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from app.config import settings
from app.db import connect, close
from app.bot import dp, register_admin_command

logging.basicConfig(level=logging.INFO)

bot = Bot(settings.bot_token)

WEBHOOK_PATH = f"/telegram/{settings.webhook_secret}"


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not settings.render_external_url:
        raise RuntimeError(
            "RENDER_EXTERNAL_URL is missing. "
            "Check your Render Web Service."
        )

    await connect(settings.database_path)

    register_admin_command(settings.admins)

    webhook_url = (
        settings.render_external_url.rstrip("/")
        + WEBHOOK_PATH
    )

    await bot.set_webhook(
        url=webhook_url,
        secret_token=settings.webhook_secret,
        allowed_updates=dp.resolve_used_update_types(),
        drop_pending_updates=False,
    )

    logging.info("Telegram webhook configured")

    yield

    await bot.delete_webhook()
    await bot.session.close()
    await close()


app = FastAPI(
    title="Username Hunter PRO",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan
)


@app.get("/")
async def root():
    return {
        "service": "USERNAME HUNTER PRO",
        "status": "ok"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post(WEBHOOK_PATH)
async def telegram_webhook(request: Request):
    secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token"
    )

    if secret != settings.webhook_secret:
        raise HTTPException(
            status_code=403,
            detail="Forbidden"
        )

    try:
        payload = await request.json()

        update = Update.model_validate(
            payload,
            context={"bot": bot}
        )

        await dp.feed_update(bot, update)

    except Exception:
        logging.exception("Failed to process Telegram update")

    return JSONResponse({"ok": True})
