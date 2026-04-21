from typing import Literal, Protocol


class INotificationInboxRepository(Protocol):
    """Интерфейс репозитория для работы с паттерном inbox для уведомлений."""

    async def is_processed(self, event_id: int) -> bool:
        """Проверяет обработано ли уже событие.

        Args:
            event_id (int): id события

        Raises:
            IntegrationError: при ошибках интеграции с внешними сервисами

        Returns:
            bool: True если уже обработано, иначе False

        """
        ...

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
