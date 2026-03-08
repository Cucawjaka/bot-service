from typing import cast

import structlog
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from dishka.integrations.aiogram import FromDishka

from application.dto.link import GetLinksDTO, LinkToDeleteDTO
from application.dto.request_context import RequestContextDTO
from application.use_cases.list_links import ListLinksUseCase
from application.use_cases.untrack_link import UntrackLinkUseCase
from errors.application import ChatDoesNotExistError, NotFoundError

logger = structlog.getLogger(__name__)

links_router: Router = Router()


@links_router.message(Command("untrack"))
async def untrack_link_handler(
    message: Message,
    use_case: FromDishka[UntrackLinkUseCase],
    trace_id: str,
) -> None:
    """Хэндлер для обработки команды /untrack.

    Args:
        message (Message): сообщение от пользователя
        use_case (LinkUntrackUseCase): use case для удаления ссылки из отслеживания
        trace_id (str): идентификатор запроса

    """
    logger.info("Команда /untrack получена", command="untrack", chat_id=message.chat.id)

    try:
        _, link = cast(str, message.text).split()
    except ValueError:
        await message.answer("Неверный формат команды. Используйте: /untrack <ссылка>")
        return

    try:
        await use_case.execute(
            LinkToDeleteDTO(chat_id=message.chat.id, link=link),
            context=RequestContextDTO(trace_id=trace_id),
        )
        await message.answer("Ссылка успешно удалена")
    except NotFoundError:
        await message.answer("Чат не зарегистрирован или ссылка не отслеживается")
    except Exception as e:
        logger.exception(
            "Ошибка при удалении ссылки", error=str(e), chat_id=message.chat.id
        )
        await message.answer("Ошибка при удалении ссылки")


@links_router.message(Command("list"))
async def list_links_handler(
    message: Message,
    use_case: FromDishka[ListLinksUseCase],
    trace_id: str,
) -> None:
    """Хэндлер для обработки команды /list.

    Args:
        message (Message): сообщение от пользователя
        use_case (ListLinksUseCase): use case для получения списка отслеживаемых ссылок
        trace_id (str): идентификатор запроса

    """
    logger.info("Команда /list получена", command="list", chat_id=message.chat.id)

    tags: list[str] = cast(str, message.text).split()[1:]

    try:
        if links := await use_case.execute(
            GetLinksDTO(chat_id=message.chat.id, tags=tags),
            context=RequestContextDTO(trace_id=trace_id),
        ):
            await message.answer(
                "Отслеживаемые ссылки:\n" + "\n".join(link.link for link in links)
            )
        else:
            await message.answer("Нет отслеживаемых ссылок")
    except ChatDoesNotExistError:
        await message.answer("Чат не зарегистрирован, используйте команду /start")
    except Exception as e:
        logger.exception(
            "Ошибка при получении списка ссылок", error=str(e), chat_id=message.chat.id
        )
        await message.answer("Ошибка при получении списка ссылок")
