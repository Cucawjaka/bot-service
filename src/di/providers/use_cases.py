from dishka import Provider, Scope, provide

from application.interfaces.repositories.chat import IChatRepository
from application.interfaces.repositories.link import ILinkRepository
from application.services.user_notification import UserNotificationService
from application.use_cases.list_links import ListLinksUseCase
from application.use_cases.register_chat import RegisterChatUseCase
from application.use_cases.send_notification import SendNotificationUseCase
from application.use_cases.track_link import TrackLinkUseCase
from application.use_cases.untrack_link import UntrackLinkUseCase


class UseCasesProvider(Provider):
    """Провайдер для разрешения зависимостей, связанных с use cases."""

    @provide(scope=Scope.REQUEST)
    def send_notification_use_case(
        self, notification_service: UserNotificationService
    ) -> SendNotificationUseCase:
        """Фабрика для создания экземпляра SendNotificationUseCase.

        Args:
            notification_service (UserNotificationService):
                сервис для отправки уведомлений пользователю.

        Returns:
            SendNotificationUseCase: экземпляр SendNotificationUseCase.

        """
        return SendNotificationUseCase(notification_service=notification_service)

    @provide(scope=Scope.APP)
    def link_untrack_use_case(
        self, link_repository: ILinkRepository
    ) -> UntrackLinkUseCase:
        """Фабрика для создания экземпляра UntrackLinkUseCase.

        Args:
            link_repository (ILinkRepository): репозиторий для работы со ссылками


        Returns:
            UntrackLinkUseCase: экземпляр UntrackLinkUseCase.

        """
        return UntrackLinkUseCase(link_repository=link_repository)

    @provide(scope=Scope.APP)
    def list_link_use_case(self, link_repository: ILinkRepository) -> ListLinksUseCase:
        """Фабрика для создания экземпляра ListLinksUseCase.

        Args:
            link_repository (ILinkRepository): репозиторий для работы со ссылками


        Returns:
            ListLinksUseCase: экземпляр ListLinksUseCase.

        """
        return ListLinksUseCase(link_repository=link_repository)

    @provide(scope=Scope.APP)
    def track_link_use_case(self, link_repository: ILinkRepository) -> TrackLinkUseCase:
        """Фабрика для создания экземпляра TrackLinkUseCase.

        Args:
            link_repository (ILinkRepository): репозиторий для работы со ссылками


        Returns:
            TrackLinkUseCase: экземпляр TrackLinkUseCase.

        """
        return TrackLinkUseCase(link_repository=link_repository)

    @provide(scope=Scope.APP)
    def start_use_case(self, chat_repository: IChatRepository) -> RegisterChatUseCase:
        """Фабрика для создания экземпляра RegisterChatUseCase.

        Args:
            chat_repository (IChatRepository): репозиторий для работы с чатамиы.


        Returns:
            RegisterChatUseCase: экземпляр RegisterChatUseCase.

        """
        return RegisterChatUseCase(chat_repository=chat_repository)
