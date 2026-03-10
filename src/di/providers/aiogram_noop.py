from dishka import Provider, Scope, provide

from application.interfaces.notification_sender import INotificationSender
from infrastructure.bot.senders.noop_sender import NoopSender


class NoopAiogramProvider(Provider):
    """Провайдер для разрешения зависимостей, связанный с aiogram."""

    @provide(scope=Scope.REQUEST)
    def noop_sender(
        self,
    ) -> INotificationSender:
        """Фабрика для создания экземпляра NoopSender.

        Returns
            NoopSender: экземпляр NoopSender.

        """
        return NoopSender()
