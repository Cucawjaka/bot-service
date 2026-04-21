from dishka import Provider, Scope, provide

from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)
from config import KafkaConfig
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor


class SupervisorProvider(Provider):
    """Провайдер для разрешения зависимостей, связанных с оркестраторами."""

    @provide(scope=Scope.APP)
    def notify_supervisor(
        self, kafka_config: KafkaConfig, inbox_repository: INotificationInboxRepository
    ) -> NotifyRunnersSupervisor:
        """Создает оркестратор для управления NotifyRunner."""
        return NotifyRunnersSupervisor(
            processing_retries=kafka_config.kafka_message_processing_retries_count,
            inbox_repository=inbox_repository,
        )
