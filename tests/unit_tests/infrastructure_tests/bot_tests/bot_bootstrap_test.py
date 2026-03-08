from dishka import AsyncContainer
from pytest_mock import MockerFixture

from infrastructure.bot.bootstrap import create_dispatcher


def test_create_dispatcher(mocker: MockerFixture) -> None:
    """Проверяет сборку Dispatcher."""
    container = mocker.Mock(spec=AsyncContainer)

    dispatcher_mock = mocker.Mock()

    mocker.patch(
        "infrastructure.bot.bootstrap.Dispatcher",
        return_value=dispatcher_mock,
    )
    log_middleware_mock = mocker.patch("infrastructure.bot.bootstrap.LogMiddleware")
    setup_dishka_mock = mocker.patch("infrastructure.bot.bootstrap.setup_dishka")
    links_router_mock = mocker.patch("infrastructure.bot.bootstrap.links_router")
    links_track_router_mock = mocker.patch(
        "infrastructure.bot.bootstrap.links_track_router"
    )
    core_router_mock = mocker.patch("infrastructure.bot.bootstrap.core_router")

    create_dispatcher(container)

    dispatcher_mock.message.middleware.assert_any_call(log_middleware_mock.return_value)
    dispatcher_mock.include_router.assert_any_call(links_router_mock)
    dispatcher_mock.include_router.assert_any_call(links_track_router_mock)
    dispatcher_mock.include_router.assert_any_call(core_router_mock)

    setup_dishka_mock.assert_called_once_with(
        container=container,
        router=dispatcher_mock,
        auto_inject=True,
    )
