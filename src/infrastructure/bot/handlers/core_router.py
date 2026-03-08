import structlog
from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from dishka.integrations.aiogram import FromDishka

from application.dto.request_context import RequestContextDTO
from application.use_cases.register_chat import RegisterChatUseCase

logger = structlog.getLogger(__name__)

COMMANDS = [
    {"command": "start", "description": "Запуск бота"},
    {
        "command": "help",
        "description": "Получение справки по доступным командам",
    },
    {"command": "track", "description": "Начать отслеживание ссылки с тегами"},
    {"command": "untrack", "description": "Прекратить отслеживание ссылки"},
    {"command": "list", "description": "Показать список отслеживаемых ссылок"},
]


core_router: Router = Router()


@core_router.message(CommandStart())
async def command_start_handler(
    message: Message,
    use_case: FromDishka[RegisterChatUseCase],
    trace_id: str,
) -> None:
    """Хэндлер для обработки команды /start.

    Args:
        message (Message): сообщение от пользователя
        use_case (RegisterChatUseCase): use case для регистрации чата
        trace_id (str): идентификатор запроса

    """
    logger.info("Команда /start получена", command="start", chat_id=message.chat.id)

    await message.answer(
        "Добро пожаловать! Это бот который будет помогать вам отслеживать уведомления. "
        " Используйте /help чтобы посмотреть доступные команды"
    )

    try:
        await use_case.execute(
            chat_id=message.chat.id, context=RequestContextDTO(trace_id=trace_id)
        )
    except Exception as e:
        logger.exception(
            "Ошибка при регистрации чата", error=str(e), chat_id=message.chat.id
        )
        await message.answer("Ошибка при регистрации чата")
        return


@core_router.message(Command("help"))
async def command_help_handler(message: Message) -> None:
    """Хэндлер для обработки команды /help.

    Args:
        message (Message): сообщение от пользователя

    """
    logger.info("Комадна /help получена", command="help", chat_id=message.chat.id)

    text: str = "Доступные команды:\n" + "\n".join(
        f'/{command["command"]}: {command["description"]}' for command in COMMANDS
    )
    await message.answer(text)


@core_router.message()
async def unknown_command_handler(message: Message) -> None:
    """Хэндлер для обработки неизвестнойкоманды.

    Args:
        message (Message): сообщение от пользователя

    """
    logger.info(
        "Получена неизвестная команда", command=message.text, chat_id=message.chat.id
    )

    if message.text:
        await message.answer(
            f"Неизвестная команда {message.text}, используйте /help, "
            "чтобы просмотреть список доступных команд"
        )
        return
    await message.answer(
        "Неподдерживаемый тип сообщения, используйте /help, "
        "чтобы просмотреть список доступных команд"
    )
