import structlog
from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from application.services.command import command_service

logger = structlog.getLogger("bot-handler")


router: Router = Router()


@router.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """Хэндлер для обработки команды /start.

    Args:
    ----
        message (Message): сообщение от пользователя

    """
    logger.info("Command /startreceived", command="start")

    text: str = command_service.start()
    await message.answer(text)


@router.message(Command("help"))
async def command_help_handler(message: Message) -> None:
    """Хэндлер для обработки команды /help.

    Args:
    ----
        message (Message): сообщение от пользователя

    """
    logger.info("Command /help received", command="help")

    text: str = command_service.help()
    await message.answer(text)


@router.message()
async def unknown_command_handler(message: Message) -> None:
    """Хэндлер для обработки неизвестнойкоманды.

    Args:
    ----
        message (Message): сообщение от пользователя

    """
    logger.info("Unknown command received", command=message.text)

    text: str = command_service.unknown_command(message.text)
    await message.answer(text)
