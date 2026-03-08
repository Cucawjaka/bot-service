import asyncio
from typing import TYPE_CHECKING, Any, cast

from application.interfaces.notification_sender import INotificationSender
from domain.notification import Notification

if TYPE_CHECKING:
    from collections.abc import Coroutine


class UserNotificationService:
    """Сервис для отправки уведомлений пользователям."""

    def __init__(self, notification_sender: INotificationSender) -> None:
        self._notification_sender = notification_sender

    async def send_many(
        self, notifications: list[Notification]
    ) -> dict[int, BaseException]:
        """Отправка уведомлений пользователям.

        Args:
            notifications (list[Notification]): список уведомлений для отправки.

        """
        tasks: list[Coroutine[Any, Any, None]] = [
            self._notification_sender.send(notification)
            for notification in notifications
        ]
        results: list[BaseException | None] = await asyncio.gather(
            *tasks, return_exceptions=True
        )

        errors: dict[int, BaseException] = {}

        for i in range(len(results)):
            if isinstance(results[i], BaseException):
                errors[notifications[i].chat_id] = cast(BaseException, results[i])

        return errors
