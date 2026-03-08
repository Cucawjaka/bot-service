import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.link import LinkUpdatedDTO
from application.use_cases.send_notification import SendNotificationUseCase
from domain.notification import Notification


@pytest.mark.asyncio
async def test_execute(
    mocker: MockerFixture,
    send_notification_use_case: SendNotificationUseCase,
    mock_notification_service: AsyncMockType,
) -> None:
    """Проверяет работу метода execute() и логирование ошибок."""
    input_data = LinkUpdatedDTO(
        link_id="1", url="example.com", description="", tg_chat_ids=[1, 2]
    )

    mock_notification_service.send_many.return_value = {
        1: RuntimeError("error"),
    }
    logger_error_mock = mocker.patch(
        "application.use_cases.send_notification.logger.error"
    )

    await send_notification_use_case.execute(input_data)

    mock_notification_service.send_many.assert_awaited_once_with(
        [
            Notification(
                chat_id=1,
                url="example.com",
                message="Ссылка обновлена: example.com. ",
            ),
            Notification(
                chat_id=2,
                url="example.com",
                message="Ссылка обновлена: example.com. ",
            ),
        ]
    )
    logger_error_mock.assert_called_with(
        "Ошибка при отправке уведомления",
        error="error",
        chat_id=1,
    )
