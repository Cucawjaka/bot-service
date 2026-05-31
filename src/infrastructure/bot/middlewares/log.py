from collections.abc import Awaitable, Callable
from time import monotonic
from typing import TYPE_CHECKING, Any
from uuid import uuid4

import structlog
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from structlog.contextvars import bind_contextvars, clear_contextvars

from infrastructure.metrics.metrics import (
    COMMAND_REQUEST_COUNTER,
    USER_MESSAGES_COUNTER,
)

if TYPE_CHECKING:
    from aiogram.filters import CommandObject

logger = structlog.getLogger(__name__)


class LogMiddleware(BaseMiddleware):
    """Класс для логирования входящих сообщений."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:  # noqa: ANN401
        """Метод для логирования входящих сообщений от Telegram.

            Генерирует уникальный trace_id для каждого сообщения. Также измеряет время
            обработки сообщения и логирует его после отправки ответа.

        Args:
            handler (Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]]):
                Хэндлер, который будет вызван после выполнения middleware
            event (TelegramObject): входящее событие от Telegram
            data (dict[str, Any]): словарь с данными, который будет передан в хэндлер

        Returns:
            Any: результат выполнения хэндлера

        """
        trace_id = str(uuid4())
        data["trace_id"] = trace_id

        clear_contextvars()
        bind_contextvars(service_name="bot-service", trace_id=trace_id)

        command: CommandObject | None = data.get("command")

        start_time = monotonic()

        result = await handler(event, data)

        if command is not None:
            COMMAND_REQUEST_COUNTER.labels(command=command.command).inc()
        USER_MESSAGES_COUNTER.inc()

        duration_ms = int((monotonic() - start_time) * 1000)

        logger.info("Ответ отправлен", duration=duration_ms)

        return result
