from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import TypedDict

from application.dto.request_context import RequestContextDTO


class NotifyEventPayload(TypedDict):
    """Класс для описания типов полей в сообщении."""

    event_id: int
    id: str
    url: str
    description: str
    tgChatIds: list[int]
    trace_id: str


@dataclass(frozen=True, slots=True)
class NotifyEventDTO:
    """DTO для хранения информации о событии обновления ссылки."""

    event_id: int
    link_id: str
    url: str
    tg_chat_ids: list[int]
    description: str = field(default="Получено обновление по ссылке")


@dataclass(slots=True, frozen=True)
class ReceivedNotificationMessage:
    """Класс для хранения информации о сообщении из кафки."""

    event: NotifyEventDTO
    context: RequestContextDTO
    _ack_callback: Callable[[], Awaitable[None]]
    _reject_callback: Callable[[Exception, list[int] | None], Awaitable[None]]

    async def ack(self) -> None:
        """Подтвердить корректную обработку сообщения."""
        await self._ack_callback()

    async def reject(self, e: Exception, tg_chat_ids: list[int] | None = None) -> None:
        """Сообщить о неудачной обработке сообщения."""
        await self._reject_callback(e, tg_chat_ids)
