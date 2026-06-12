from collections.abc import Generator

import pytest
from aiogram import Bot, Dispatcher
from dishka import Provider, Scope
from fastapi.testclient import TestClient
from pytest_mock import MockerFixture

from application.interfaces.notification_sender import INotificationSender
from config import AppConfig, RestServerConfig
from di.container import create_container
from infrastructure.rest_server.bootstrap import create_app


@pytest.fixture
def mock_bot(mocker: MockerFixture) -> Bot:
    """Создает мок для aiogram Bot."""
    return mocker.AsyncMock(spec=Bot)


@pytest.fixture
def mock_sender(mocker: MockerFixture) -> INotificationSender:
    """Создает мок для отправителя уведомлений."""
    return mocker.AsyncMock(spec=INotificationSender)


class TestAiogramProvider(Provider):
    """Провайдер для тестирования, который возвращает моки."""

    scope = Scope.APP

    def __init__(
        self,
        bot_mock: Bot,
        sender_mock: INotificationSender,
    ) -> None:
        super().__init__()

        self.provide(lambda: bot_mock, provides=Bot)
        self.provide(lambda: sender_mock, provides=INotificationSender)


@pytest.fixture
def client(
    mocker: MockerFixture,
    mock_bot: Bot,
    mock_sender: INotificationSender,
) -> Generator[TestClient, None, None]:
    """Создает клиент для тестирования FastAPI приложения."""
    dp = mocker.AsyncMock(spec=Dispatcher)
    container = create_container(
        aiogram_provider=TestAiogramProvider(mock_bot, mock_sender)
    )

    app_config = AppConfig(
        test_mode=True,
        grpc_client_mode=False,
        grpc_server_mode=False,
        kafka_consumer_mode=False,
    )

    rest_server_config = RestServerConfig(
        rest_server_host="0.0.0.0",  # noqa: S104
        rest_server_port=8000,
        metrics_port=8011,
    )

    app = create_app(
        dp,
        container,
        pushgateway_metrics_runner=mocker.Mock(),
        app_config=app_config,
        rest_server_config=rest_server_config,
    )
    with TestClient(app) as test_client:
        yield test_client
