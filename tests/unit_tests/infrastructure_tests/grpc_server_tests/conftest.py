import pytest
from grpc.aio import ServicerContext
from pytest_mock import MockerFixture, MockType

from application.use_cases.send_notification import SendNotificationUseCase


@pytest.fixture
def mock_context(mocker: MockerFixture) -> MockType:
    """Создает мок grpc контекста."""
    context = mocker.Mock(spec=ServicerContext)
    context.abort = mocker.AsyncMock()
    return context


@pytest.fixture
def mock_use_case(mocker: MockerFixture) -> MockType:
    """Создает мок use case отправки уведомлений."""
    use_case = mocker.Mock(spec=SendNotificationUseCase)
    use_case.execute = mocker.AsyncMock()
    return use_case
