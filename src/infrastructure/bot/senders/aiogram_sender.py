from aiogram import Bot

from domain.notification import Notification
from infrastructure.metrics.metrics import SEND_NOTIFICATION_COUNTER


class AiogramSender:
    """Реализация интерфейса для отправки сообщений пользователю."""

    def __init__(self, bot: Bot) -> None:
        self._bot = bot

    async def send(self, notification: Notification) -> None:
        """Отправляет уведомление.

        Args:
            notification (Notification): уведомление для отправки.

        """
        await self._bot.send_message(
            chat_id=notification.chat_id, text=notification.message
        )

        SEND_NOTIFICATION_COUNTER.inc()
