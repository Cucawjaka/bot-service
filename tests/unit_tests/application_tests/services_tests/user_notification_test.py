import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.services.user_notification import UserNotificationService


@pytest.mark.asyncio
async def test_send_many(
    mocker: MockerFixture,
    mock_sender: AsyncMockType,
    user_notification_service: UserNotificationService,
) -> None:
    """Проверяет выполнение и обработку ошибок метода send_many()."""
    notification1_mock = mocker.Mock(chat_id=1)
    notification2_mock = mocker.Mock(chat_id=2)
    notification3_mock = mocker.Mock(chat_id=3)
    notifications = [
        notification1_mock,
        notification2_mock,
        notification3_mock,
    ]

    mock_sender.send.side_effect = [None, RuntimeError("error"), None]

    errors = await user_notification_service.send_many(notifications)

    assert isinstance(errors[2], RuntimeError)

    mock_sender.send.assert_any_call(notification1_mock)
    mock_sender.send.assert_any_call(notification2_mock)
    mock_sender.send.assert_any_call(notification3_mock)
