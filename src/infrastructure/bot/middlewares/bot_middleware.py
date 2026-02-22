import time
import uuid
from collections.abc import Awaitable, Callable
from typing import Any

import structlog
from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

logger = structlog.getLogger("bot_middleware")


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
        ----
            handler (Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]]):
                Хэндлер, который будет вызван после выполнения middleware
            event (TelegramObject): входящее событие от Telegram
            data (dict[str, Any]): словарь с данными, который будет передан в хэндлер

        Returns:
        -------
            Any: результат выполнения хэндлера

        """
        if not isinstance(event, Message):
            return await handler(event, data)

        trace_id: uuid.UUID = uuid.uuid4()

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            service_name="bot-service", trace_id=str(trace_id), chat_id=event.chat.id
        )
        start_time = time.monotonic()

        result = await handler(event, data)

        duration_ms = int((time.monotonic() - start_time) * 1000)
        logger.info("Response sent", duration=duration_ms)

        return result
