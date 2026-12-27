from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    bot_token: str = Field(alias="BOT_TOKEN")
    webhook_secret: str = Field(alias="WEBHOOK_SECRET")
    render_external_url: str = Field(
        default="",
        alias="RENDER_EXTERNAL_URL"
    )
    admin_ids: str = Field(default="", alias="ADMIN_IDS")
    database_path: str = Field(
        default="data/usernamehunter.db",
        alias="DATABASE_PATH"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        populate_by_name=True
    )

    @property
    def admins(self) -> set[int]:
        return {
            int(x.strip())
            for x in self.admin_ids.split(",")
            if x.strip().isdigit()
        }


settings = Settings()
