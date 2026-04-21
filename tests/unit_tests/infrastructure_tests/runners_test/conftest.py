import asyncio

import pytest
from pytest_mock import AsyncMockType, MockerFixture, MockType

from application.dto.notification import NotifyEventDTO, ReceivedNotificationMessage
from application.dto.request_context import RequestContextDTO
from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)
from application.use_cases.send_notification import SendNotificationUseCase
from infrastructure.runners.notify import NotifyRunner


@pytest.fixture
def notification_ack_callback(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок колбэка подтверждения сообщения."""
    return mocker.AsyncMock()


@pytest.fixture
def notification_reject_callback(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок колбэка отправки сообщения в dlq."""
    return mocker.AsyncMock()


@pytest.fixture
def received_notification_message(
    notification_ack_callback: AsyncMockType,
    notification_reject_callback: AsyncMockType,
) -> ReceivedNotificationMessage:
    """Создает сообщение для обработки NotifyRunner."""
    return ReceivedNotificationMessage(
        event=NotifyEventDTO(
            event_id=1,
            link_id="1",
            url="https://github.com",
            tg_chat_ids=[1, 2],
            description="test",
        ),
        context=RequestContextDTO(trace_id="trace-id"),
        _ack_callback=notification_ack_callback,
        _reject_callback=notification_reject_callback,
    )


@pytest.fixture
def mock_inbox_repository(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок inbox репозитория."""
    repository = mocker.AsyncMock(spec=INotificationInboxRepository)
    repository.is_processed.return_value = False
    return repository


@pytest.fixture
def mock_send_notification_use_case(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок use case отправки уведомлений."""
    use_case = mocker.Mock(spec=SendNotificationUseCase)
    use_case.execute = mocker.AsyncMock()
    return use_case


@pytest.fixture
def mock_request_container(
    mocker: MockerFixture,
    mock_send_notification_use_case: AsyncMockType,
) -> MockType:
    """Создает request scoped ioc контейнер."""
    container = mocker.Mock()
    container.get = mocker.AsyncMock(return_value=mock_send_notification_use_case)
    return container


@pytest.fixture
def mock_container(
    mocker: MockerFixture,
    mock_request_container: MockType,
) -> AsyncMockType:
    """Создает ioc контейнер с поддержкой."""
    container_context = mocker.AsyncMock()
    container_context.__aenter__.return_value = mock_request_container
    container_context.__aexit__.return_value = False

    container = mocker.Mock()
    container.return_value = container_context
    return container


@pytest.fixture
def sleep_mock(mocker: MockerFixture) -> None:
    """Подменяет asyncio.sleep."""
    mocker.patch(
        "infrastructure.runners.notify.asyncio.sleep",
        new=mocker.AsyncMock(),
    )


@pytest.fixture
def notify_runner(mock_inbox_repository: AsyncMockType) -> NotifyRunner:
    """Создает экземпляр NotifyRunner."""
    return NotifyRunner(
        queue=asyncio.Queue(),
        processing_retries=3,
        retry_delay_seconds=1,
        inbox_repository=mock_inbox_repository,
    )
