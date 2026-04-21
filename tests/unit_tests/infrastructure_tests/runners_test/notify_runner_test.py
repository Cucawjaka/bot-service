import pytest
from pytest_mock import AsyncMockType

from application.dto.notification import ReceivedNotificationMessage
from application.use_cases.send_notification import NotificationSendResult
from infrastructure.runners.notify import NotifyRunner


@pytest.mark.asyncio
async def test__process_notification_message(
    notify_runner: NotifyRunner,
    received_notification_message: ReceivedNotificationMessage,
    mock_container: AsyncMockType,
    mock_inbox_repository: AsyncMockType,
    mock_send_notification_use_case: AsyncMockType,
    notification_ack_callback: AsyncMockType,
    notification_reject_callback: AsyncMockType,
) -> None:
    """Проверяет успешную обработку сообщения."""
    mock_send_notification_use_case.execute.return_value = NotificationSendResult()

    await notify_runner._process_notification_message(
        notification_message=received_notification_message,
        container=mock_container,
    )

    mock_inbox_repository.mark_processed.assert_awaited_once_with(
        event_id=1,
        status="DELIVERED",
    )
    notification_ack_callback.assert_awaited_once()
    notification_reject_callback.assert_not_awaited()


@pytest.mark.asyncio
async def test__process_notification_message_for_already_processed_event(
    notify_runner: NotifyRunner,
    received_notification_message: ReceivedNotificationMessage,
    mock_container: AsyncMockType,
    mock_inbox_repository: AsyncMockType,
    mock_send_notification_use_case: AsyncMockType,
    notification_ack_callback: AsyncMockType,
    notification_reject_callback: AsyncMockType,
) -> None:
    """Проверяет подтверждение уже обработанного сообщения без повторной отправки."""
    mock_inbox_repository.is_processed.return_value = True

    await notify_runner._process_notification_message(
        notification_message=received_notification_message,
        container=mock_container,
    )

    mock_send_notification_use_case.execute.assert_not_awaited()
    notification_ack_callback.assert_awaited_once()
    notification_reject_callback.assert_not_awaited()


@pytest.mark.asyncio
async def test__process_notification_message_retries_after_error_and_succeeds(  # noqa: PLR0913
    notify_runner: NotifyRunner,
    received_notification_message: ReceivedNotificationMessage,
    mock_container: AsyncMockType,
    mock_inbox_repository: AsyncMockType,
    mock_send_notification_use_case: AsyncMockType,
    notification_ack_callback: AsyncMockType,
    notification_reject_callback: AsyncMockType,
    sleep_mock: None,  # noqa: ARG001
) -> None:
    """Проверяет повторную обработку сообщения после временной ошибки."""
    mock_send_notification_use_case.execute.side_effect = [
        RuntimeError("test"),
        NotificationSendResult(),
    ]

    await notify_runner._process_notification_message(
        notification_message=received_notification_message,
        container=mock_container,
    )

    assert mock_send_notification_use_case.execute.await_count == 2  # noqa: PLR2004
    mock_inbox_repository.mark_processed.assert_awaited_once_with(
        event_id=1,
        status="DELIVERED",
    )
    notification_ack_callback.assert_awaited_once()
    notification_reject_callback.assert_not_awaited()


@pytest.mark.asyncio
async def test_process_notification_message_sends_to_dlq_after_retry_limit(  # noqa: PLR0913
    notify_runner: NotifyRunner,
    received_notification_message: ReceivedNotificationMessage,
    mock_container: AsyncMockType,
    mock_inbox_repository: AsyncMockType,
    mock_send_notification_use_case: AsyncMockType,
    notification_ack_callback: AsyncMockType,
    notification_reject_callback: AsyncMockType,
    sleep_mock: None,  # noqa: ARG001
) -> None:
    """Проверяет отправку сообщения в dlq после исчерпания лимита попыток."""
    mock_send_notification_use_case.execute.side_effect = [
        NotificationSendResult(errors={2: RuntimeError("first")}),
        NotificationSendResult(errors={2: RuntimeError("second")}),
        NotificationSendResult(errors={2: RuntimeError("third")}),
    ]

    await notify_runner._process_notification_message(
        notification_message=received_notification_message,
        container=mock_container,
    )

    assert mock_send_notification_use_case.execute.await_count == 3  # noqa: PLR2004

    notification_ack_callback.assert_not_awaited()
    notification_reject_callback.assert_awaited_once()
    mock_inbox_repository.mark_processed.assert_awaited_once_with(
        event_id=1,
        status="DLQ",
    )
