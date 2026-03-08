from typing import Protocol

from domain.notification import Notification


class INotificationSender(Protocol):
    """Интерфейс для отправки уведомлений."""

    async def send(self, notification: Notification) -> None:
        """Отправляет уведомление.

        Args:
            notification (Notification): уведомление для отправки.

        """
