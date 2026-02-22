from pathlib import Path
from typing import ClassVar

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"


class BaseConfig(BaseSettings):
    """Класс с базовыми настройками для конфигурации."""

    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=ENV_PATH, env_file_encoding="utf-8", extra="ignore"
    )


class TelegramConfig(BaseConfig):
    """Класс с конфигурацией для Telegram бота."""

    bot_token: SecretStr = Field(default=...)
