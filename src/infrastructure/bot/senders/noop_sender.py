from domain.notification import Notification
from infrastructure.metrics.metrics import SEND_NOTIFICATION_COUNTER


class NoopSender:
    """Реализация интерфейса для отправки сообщений пользователю."""

    async def send(self, notification: Notification) -> None:  # noqa: ARG002
        """Отправляет уведомление.

        Args:
            notification (Notification): уведомление для отправки.

        """
        SEND_NOTIFICATION_COUNTER.inc()
