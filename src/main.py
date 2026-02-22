import asyncio

import structlog
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from application.services.command import command_service
from config import TelegramConfig
from infrastructure.bot.handlers.handlers import router
from infrastructure.bot.middlewares.bot_middleware import LogMiddleware

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.getLogger("bot-service")


async def main() -> None:
    """Точка запуска приложения."""
    dp: Dispatcher = Dispatcher()
    router.message.middleware(LogMiddleware())
    dp.include_router(router)

    try:
        bot_config = TelegramConfig()
    except Exception as e:
        logger.exception("Failed to load configuration", error=str(e))
        return

    bot: Bot = Bot(token=bot_config.bot_token.get_secret_value())
    await bot.set_my_commands(
        [BotCommand(**command) for command in command_service.commands]
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    logger.info("Start server")
    asyncio.run(main())
