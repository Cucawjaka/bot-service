from aiogram import Bot, Dispatcher
from dishka import AsyncContainer
from fastapi.testclient import TestClient
from pytest_mock import MockerFixture

from infrastructure.rest_server.bootstrap import create_app


def test_lifespan(mocker: MockerFixture) -> None:
    """Проверяет корректную работу lifespan сообытий."""
    dp = mocker.Mock(spec=Dispatcher)
    container = mocker.Mock(spec=AsyncContainer)
    bot = mocker.Mock(spec=Bot)

    container.get.return_value = bot

    app = create_app(dp, container)

    with TestClient(app) as _:
        bot.set_my_commands.assert_awaited_once()
        dp.start_polling.assert_called_once_with(
            bot, skip_updates=True, handle_signals=False, close_bot_session=False
        )

    dp.stop_polling.assert_awaited_once()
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

    create_app(dp, container)

    create_lifespan_mock.assert_called_once_with(
        container,
        dp,
        test_mode=False,
        grpc_mode=False,
    )
    setup_dishka_mock.assert_called_once_with(container=container, app=app_mock)

    app_mock.middleware.assert_called_once_with("http")
    app_mock.include_router.assert_called_once()
    app_mock.exception_handler.assert_called_once()
