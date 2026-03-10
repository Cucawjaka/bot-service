from domain.notification import Notification


class NoopSender:
    """Реализация интерфейса для отправки сообщений пользователю."""

    async def send(self, notification: Notification) -> None:  # noqa: ARG002
        """Отправляет уведомление.

        Args:
            notification (Notification): уведомление для отправки.

        """
        return
