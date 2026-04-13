import httpx
import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.request_context import RequestContextDTO
from infrastructure.grpc.protos.scrapper_service import (
    srcapper_service_pb2_grpc as pb2_grpc,
)
from infrastructure.repositories.chat.grpc import (
    ChatRestRepository as ChatGrpcRepository,
)
from infrastructure.repositories.chat.rest import ChatRestRepository
from infrastructure.repositories.link.grpc import (
    LinkRestRepository as LinkGrpcRepository,
)
from infrastructure.repositories.link.rest import LinkRestRepository


@pytest.fixture
def mock_httpx_client(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок http клиент."""
    return mocker.AsyncMock(spec=httpx.AsyncClient)


@pytest.fixture
def chat_rest_repository(
    mock_httpx_client: AsyncMockType,
) -> ChatRestRepository:
    """Создает экземпляр ChatRestRepository."""
    return ChatRestRepository(client=mock_httpx_client)


@pytest.fixture
def link_rest_repository(
    mock_httpx_client: AsyncMockType,
) -> LinkRestRepository:
    """Создает экземпляр LinkRestRepository."""
    return LinkRestRepository(client=mock_httpx_client)


@pytest.fixture
def context() -> RequestContextDTO:
    """Создает экземпляр RequestContextDTO для тестов."""
    return RequestContextDTO(trace_id="test")


@pytest.fixture
def mock_scrapper_grpc_client(mocker: MockerFixture) -> AsyncMockType:
    """Создает мок grpc клиента ScrapperServiceStub."""
    client = mocker.Mock(spec=pb2_grpc.ScrapperServiceStub)
    client.RegisterChat = mocker.AsyncMock()
    client.DeleteChat = mocker.AsyncMock()
    client.TrackLink = mocker.AsyncMock()
    client.UntrackLink = mocker.AsyncMock()
    client.GetTrackedLinks = mocker.AsyncMock()
    return client


@pytest.fixture
def chat_grpc_repository(
    mock_scrapper_grpc_client: AsyncMockType,
) -> ChatGrpcRepository:
    """Создает экземпляр ChatRestRepository."""
    return ChatGrpcRepository(client=mock_scrapper_grpc_client)


@pytest.fixture
def link_grpc_repository(
    mock_scrapper_grpc_client: AsyncMockType,
) -> LinkGrpcRepository:
    """Создает экземпляр LinkRestRepository."""
    return LinkGrpcRepository(client=mock_scrapper_grpc_client)
