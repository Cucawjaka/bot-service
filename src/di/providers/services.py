from dishka import Provider, Scope, provide

from application.interfaces.notification_sender import INotificationSender
from application.services.user_notification import UserNotificationService
from application.services.validate_link import ValidateLinkServise


class ServicesProvider(Provider):
    """Провайдер для разрешения зависимостей, связанных с сервисами."""

    @provide(scope=Scope.REQUEST)
    def user_notification_service(
        self,
        aiogram_sender: INotificationSender,
    ) -> UserNotificationService:
        """Фабрика для создания экземпляра UserNotificationService.

        Args:
            aiogram_sender (INotificationSender):
                реализация интерфейса для отправки сообщений пользователю.

        Returns:
            UserNotificationService: экземпляр UserNotificationService.

        """
        return UserNotificationService(notification_sender=aiogram_sender)

    @provide(scope=Scope.APP)
    def validate_link_service(self) -> ValidateLinkServise:
        """Фабрика для создания экземпляра ValidateLinkServise.

        Returns:
            ValidateLinkServise: экземпляр ValidateLinkServise.

        """
        return ValidateLinkServise()
