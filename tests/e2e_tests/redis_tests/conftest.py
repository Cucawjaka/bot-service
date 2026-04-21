from collections.abc import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from pydantic import SecretStr
from redis.asyncio import Redis
from testcontainers.core.container import DockerContainer

from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)
from config import RedisConfig
from infrastructure.repositories.notification_inbox.redis import (
    NotificationInboxRedisRepository,
)


@pytest.fixture(scope="session")
def redis_config() -> Generator[RedisConfig, None, None]:
    """Поднимает Redis-контейнер и возвращает конфиг для подключения."""
    container = (
        DockerContainer("redis:8.4.2-alpine3.22")
        .with_env("REDIS_PASSWORD", "secret")
        .with_command(
            "redis-server --bind 0.0.0.0 "
            "--appendonly yes "
            "--appendfsync everysec "
            "--requirepass secret"
        )
        .with_exposed_ports(6379)
    )

    container.start()

    try:
        host = container.get_container_host_ip()
        port = int(container.get_exposed_port(6379))

        yield RedisConfig(
            redis_host=host,
            redis_port=port,
            redis_password=SecretStr("secret"),
        )
    finally:
        container.stop()


@pytest_asyncio.fixture
async def redis_client(
    redis_config: RedisConfig,
) -> AsyncGenerator[Redis, None]:
    """Создает Redis-клиент для тестов."""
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


@pytest.fixture
def redis_repository(redis_client: Redis) -> INotificationInboxRepository:
    """Создает inbox репозиторий для работы с уведомлениями."""
    return NotificationInboxRedisRepository(client=redis_client)
