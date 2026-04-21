from dataclasses import dataclass, field

import structlog

from application.dto.link import LinkUpdatedDTO
from application.services.user_notification import UserNotificationService
from domain.notification import Notification

logger = structlog.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class NotificationSendResult:
    """Результат работы use case."""

    errors: dict[int, BaseException] = field(default_factory=dict)


class SendNotificationUseCase:
    """Use case для обработки обновления ссылки."""

    def __init__(self, notification_service: UserNotificationService) -> None:
        self._notification_service = notification_service

    async def execute(self, link_update: LinkUpdatedDTO) -> NotificationSendResult:
        """Обработка обновления ссылки.

        Args:
            link_update (LinkUpdatedDTO): данные обновления ссылки.

        Returns:
            NotificationSendResult: dto с информацией об ошибках

        """
        notifications: list[Notification] = [
            Notification(
                chat_id=tg_chat_id,
                url=str(link_update.url),
                message=(
                    f"Ссылка обновлена: {link_update.url}. "
                    f"{link_update.description}"
                ),
            )
            for tg_chat_id in link_update.tg_chat_ids
        ]

        errors: dict[int, BaseException] = await self._notification_service.send_many(
            notifications
        )

        for chat_id, error in errors.items():
            logger.error(
                "Ошибка при отправке уведомления",
                error=str(error),
                chat_id=chat_id,
            )

        return NotificationSendResult(errors=errors)
