from typing import Literal

from redis import RedisError
from redis.asyncio import Redis

from errors.application import IntegrationError

INBOX_NOTIFICATION_NAMESPACE = "inbox:notification"
TTL_SECONDS = 24 * 3600


class NotificationInboxRedisRepository:
    """Репозиторий для работы с паттерном inbox для уведомлений."""

    def __init__(self, client: Redis) -> None:
        self._client = client

    async def is_processed(self, event_id: int) -> bool:
        """Проверяет обработано ли уже событие.

        Args:
            event_id (int): id события

        Raises:
            IntegrationError: при ошибках интеграции с внешними сервисами

        Returns:
            bool: True если уже обработано, иначе False

        """
        try:
            return (
                await self._client.get(f"{INBOX_NOTIFICATION_NAMESPACE}:{event_id}")
                is not None
            )
        except RedisError as e:
            msg = f"Ошибка при чтении ключа из Redis, event_id={event_id}"
            raise IntegrationError(msg) from e

    async def mark_processed(
        self, event_id: int, status: Literal["DELIVERED", "DLQ"]
    ) -> None:
        """Помечает событие как обработанное.

        Args:
            event_id (int): id события
            status: (Literal["DELIVERED", "DLQ"]): статус обработки сообщения

        Raises:
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        try:
            await self._client.set(
                f"{INBOX_NOTIFICATION_NAMESPACE}:{event_id}",
                status,
                ex=TTL_SECONDS,
            )
        except RedisError as e:
            msg = f"Ошибка при записи ключа в Redis, event_id={event_id}"
            raise IntegrationError(msg) from e
