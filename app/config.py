import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str
    webhook_secret: str
    database_path: str
    batch_size: int
    admin_ids: tuple[int, ...]
    render_external_url: str

    @property
    def webhook_path(self) -> str:
        return f"/telegram/{self.webhook_secret}"


def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    secret = os.getenv("WEBHOOK_SECRET", "").strip()

    if not token:
        raise RuntimeError("BOT_TOKEN is missing")

    if not secret or len(secret) < 16:
        raise RuntimeError(
            "WEBHOOK_SECRET must contain at least 16 characters"
        )

    raw_admins = os.getenv("ADMIN_IDS", "")
    admin_ids = tuple(
        int(item.strip())
        for item in raw_admins.split(",")
        if item.strip().isdigit()
    )

    try:
        batch_size = int(os.getenv("BATCH_SIZE", "12"))
    except ValueError:
        batch_size = 12

    return Settings(
        bot_token=token,
        webhook_secret=secret,
        database_path=os.getenv(
            "DATABASE_PATH",
            "data/usernamehunter.db"
        ),
        batch_size=max(8, min(batch_size, 24)),
        admin_ids=admin_ids,
        render_external_url=os.getenv(
            "RENDER_EXTERNAL_URL", ""
        ).rstrip("/")
    )


settings = load_settings()
