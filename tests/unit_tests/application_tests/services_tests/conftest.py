import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.interfaces.notification_sender import INotificationSender
from application.services.user_notification import UserNotificationService
from application.services.validate_link import ValidateLinkServise


@pytest.fixture
def mock_sender(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок для INotificationSender."""
    return mocker.AsyncMock(speс=INotificationSender)


@pytest.fixture
def user_notification_service(
    mock_sender: AsyncMockType,
) -> UserNotificationService:
    """Создает экземпляр UserNotificationService."""
    return UserNotificationService(mock_sender)


@pytest.fixture
def validate_link_service() -> ValidateLinkServise:
    """Созлает экземпляр ValidateLinkServise."""
    return ValidateLinkServise()
