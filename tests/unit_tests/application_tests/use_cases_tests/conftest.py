import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.request_context import RequestContextDTO
from application.interfaces.repositories.chat import IChatRepository
from application.interfaces.repositories.link import ILinkRepository
from application.services.user_notification import UserNotificationService
from application.use_cases.list_links import ListLinksUseCase
from application.use_cases.register_chat import RegisterChatUseCase
from application.use_cases.send_notification import SendNotificationUseCase
from application.use_cases.track_link import TrackLinkUseCase
from application.use_cases.untrack_link import UntrackLinkUseCase


@pytest.fixture
def mock_notification_service(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок класса UserNotificationService."""
    return mocker.AsyncMock(spec=UserNotificationService)


@pytest.fixture
def mock_link_repository(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок интерфейса ILinkRepository."""
    return mocker.AsyncMock(spec=ILinkRepository)


@pytest.fixture
def mock_chat_repository(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок интерфейса IChatRepository."""
    return mocker.AsyncMock(spec=IChatRepository)


@pytest.fixture
def send_notification_use_case(
    mock_notification_service: AsyncMockType,
) -> SendNotificationUseCase:
    """Создает экземпляр SendNotificationUseCase с замокаными зависимостями."""
    return SendNotificationUseCase(notification_service=mock_notification_service)


@pytest.fixture
def list_links_use_case(mock_link_repository: AsyncMockType) -> ListLinksUseCase:
    """Создает экземпляр ListLinksUseCase с замокаными зависимостями."""
    return ListLinksUseCase(link_repository=mock_link_repository)


@pytest.fixture
def register_chat_use_case(mock_chat_repository: AsyncMockType) -> RegisterChatUseCase:
    """Создает экземпляр RegisterChatUseCase с замокаными зависимостями."""
    return RegisterChatUseCase(chat_repository=mock_chat_repository)


@pytest.fixture
def track_link_use_case(mock_link_repository: AsyncMockType) -> TrackLinkUseCase:
    """Создает экземпляр TrackLinkUseCase с замокаными зависимостями."""
    return TrackLinkUseCase(link_repository=mock_link_repository)


@pytest.fixture
def untrack_link_use_case(mock_link_repository: AsyncMockType) -> UntrackLinkUseCase:
    """Создает экземпляр UntrackLinkUseCase с замокаными зависимостями."""
    return UntrackLinkUseCase(link_repository=mock_link_repository)


@pytest.fixture
def context() -> RequestContextDTO:
    """Создает экземпляр RequestContextDTO для тестов."""
    return RequestContextDTO(trace_id="test")
