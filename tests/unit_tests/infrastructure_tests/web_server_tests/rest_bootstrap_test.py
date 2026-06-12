from aiogram import Bot, Dispatcher
from dishka import AsyncContainer
from fastapi.testclient import TestClient
from pytest_mock import MockerFixture

from config import AppConfig, RestServerConfig
from infrastructure.rest_server.bootstrap import create_app


def test_lifespan(mocker: MockerFixture) -> None:
    """Проверяет корректную работу lifespan сообытий."""
    dp = mocker.Mock(spec=Dispatcher)
    container = mocker.Mock(spec=AsyncContainer)
    bot = mocker.Mock(spec=Bot)

    app_config = AppConfig(
        test_mode=False,
        grpc_client_mode=False,
        grpc_server_mode=False,
        kafka_consumer_mode=False,
    )

    rest_server_config = RestServerConfig(
        rest_server_host="0.0.0.0",  # noqa: S104
        rest_server_port=8000,
        metrics_port=8011,
    )

    container.get.return_value = bot

    pushgateway_metrics_runner_mock = mocker.Mock()
    app = create_app(
        dp,
        container,
        pushgateway_metrics_runner=pushgateway_metrics_runner_mock,
        app_config=app_config,
        rest_server_config=rest_server_config,
    )

    with TestClient(app):
        bot.set_my_commands.assert_awaited_once()
        dp.start_polling.assert_called_once_with(
            bot, skip_updates=True, handle_signals=False, close_bot_session=False
        )

    dp.stop_polling.assert_awaited_once()
    container.close.assert_awaited_once()


def test_lifespan_with_errors(mocker: MockerFixture) -> None:
    """Проверяет обработку ошибок в lifespan."""
    dp = mocker.Mock(spec=Dispatcher)
    container = mocker.Mock(spec=AsyncContainer)

    app_config = AppConfig(
        test_mode=True,
        grpc_client_mode=False,
        grpc_server_mode=True,
        kafka_consumer_mode=True,
    )

    rest_server_config = RestServerConfig(
        rest_server_host="0.0.0.0",  # noqa: S104
        rest_server_port=8000,
        metrics_port=8011,
    )

    grpc_config = mocker.Mock()
    grpc_config.grpc_server_endpoint = "127.0.0.1:50051"

    supervisor = mocker.Mock()
    supervisor.stop = mocker.AsyncMock(side_effect=RuntimeError("test"))

    notification_dispatcher = mocker.Mock()
    notification_dispatcher.start = mocker.AsyncMock()
    notification_dispatcher.stop = mocker.AsyncMock(side_effect=RuntimeError("test"))

    grpc_server = mocker.AsyncMock()
    grpc_server.stop.side_effect = RuntimeError("test")

    container.get = mocker.AsyncMock(
        side_effect=[grpc_config, supervisor, notification_dispatcher]
    )
    container.close.side_effect = RuntimeError("test")

    mocker.patch(
        "infrastructure.rest_server.bootstrap.create_server",
        return_value=grpc_server,
    )

    pushgateway_metrics_runner_mock = mocker.Mock()
    app = create_app(
        dp,
        container,
        pushgateway_metrics_runner=pushgateway_metrics_runner_mock,
        app_config=app_config,
        rest_server_config=rest_server_config,
    )

    with TestClient(app):
        supervisor.start.assert_called_once_with(container=container)
        notification_dispatcher.start.assert_awaited_once()
        pushgateway_metrics_runner_mock.start.asset_called_once()
        grpc_server.start.assert_awaited_once()

    notification_dispatcher.stop.assert_awaited_once()
    supervisor.stop.assert_awaited_once()
    grpc_server.stop.assert_awaited_once_with(None)
    container.close.assert_awaited_once()


def test_create_app(mocker: MockerFixture) -> None:
    """Проверяет сборку FastAPI приложения."""
    dp = mocker.Mock(spec=Dispatcher)
    container = mocker.Mock(spec=AsyncContainer)

    app_mock = mocker.Mock()

    create_lifespan_mock = mocker.patch(
        "infrastructure.rest_server.bootstrap.create_lifespan",
        return_value="lifespan",
    )
    setup_dishka_mock = mocker.patch(
        "infrastructure.rest_server.bootstrap.setup_dishka"
    )

    mocker.patch("infrastructure.rest_server.bootstrap.FastAPI", return_value=app_mock)
    mocker.patch("infrastructure.rest_server.bootstrap.notification_router")
    mocker.patch("infrastructure.rest_server.bootstrap.validation_exception_handler")
    mocker.patch("infrastructure.rest_server.bootstrap.RequestValidationError")

    app_config = AppConfig(
        test_mode=False,
        grpc_client_mode=False,
        grpc_server_mode=False,
        kafka_consumer_mode=False,
    )

    rest_server_config = RestServerConfig(
        rest_server_host="0.0.0.0",  # noqa: S104
        rest_server_port=8000,
        metrics_port=8011,
    )

    pushgateway_metrics_runner_mock = mocker.Mock()
    create_app(
        dp,
        container,
        pushgateway_metrics_runner=pushgateway_metrics_runner_mock,
        app_config=app_config,
        rest_server_config=rest_server_config,
    )

    create_lifespan_mock.assert_called_once_with(
        container,
        dp,
        pushgateway_metrics_runner=pushgateway_metrics_runner_mock,
        app_config=app_config,
        rest_server_config=rest_server_config,
    )
    setup_dishka_mock.assert_called_once_with(container=container, app=app_mock)

    app_mock.middleware.assert_called_once_with("http")
    app_mock.include_router.assert_called()
    app_mock.exception_handler.assert_called_once()
