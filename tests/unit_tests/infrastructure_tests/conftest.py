import pytest
from dishka import AsyncContainer
from pytest_mock import AsyncMockType, MockerFixture

from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor


@pytest.fixture
def notify_runner_supervisor(mocker: MockerFixture) -> NotifyRunnersSupervisor:
    """Создает экземпляр NotifyRunnersSupervisor."""
    inbox_repositry = mocker.AsyncMock(spec=INotificationInboxRepository)

    return NotifyRunnersSupervisor(
        processing_retries=3, inbox_repository=inbox_repositry
    )


@pytest.fixture
def mock_container(mocker: MockerFixture) -> AsyncMockType:
    """Возвращает моковый ioc контейнер."""
    return mocker.AsyncMock(spec=AsyncContainer)
