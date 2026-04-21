from collections.abc import AsyncGenerator

from dishka import Provider, Scope, provide
from redis.asyncio import Redis

from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)
from config import RedisConfig
from infrastructure.repositories.notification_inbox.redis import (
    NotificationInboxRedisRepository,
)


class InboxRepositoriesProvider(Provider):
    """Провайдер для разрешения зависимостей, связанных с inbox репозиторием."""

    @provide(scope=Scope.APP)
    async def redis_client(
        self, redis_config: RedisConfig
    ) -> AsyncGenerator[Redis, None]:
        """Создает клиента для подключения к редису."""
        client = Redis(
            host=redis_config.redis_host,
            port=redis_config.redis_port,
            password=redis_config.redis_password.get_secret_value(),
            decode_responses=True,
        )

        try:
            yield client
        finally:
            await client.aclose()

    @provide(scope=Scope.APP)
    def redis_repository(self, redis_client: Redis) -> INotificationInboxRepository:
        """Создает inbox репозиторий для работы с уведомлениями."""
        return NotificationInboxRedisRepository(client=redis_client)
