import pytest

from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)


@pytest.mark.redis_test
@pytest.mark.asyncio
async def test_mark_processed(redis_repository: INotificationInboxRepository) -> None:
    """Проверяет добавление событий в репозиторий."""
    event_id = 1

    assert not await redis_repository.is_processed(event_id=event_id)

    await redis_repository.mark_processed(event_id=event_id, status="DLQ")

    assert await redis_repository.is_processed(event_id=event_id)

    await redis_repository.mark_processed(event_id=event_id, status="DELIVERED")

    assert await redis_repository.is_processed(event_id=event_id)
