import uuid
from typing import Any

import pytest
from pytest_mock import MockerFixture

from infrastructure.bot.middlewares.log import LogMiddleware


@pytest.mark.asyncio
async def test__call__(
    mocker: MockerFixture,
) -> None:
    """Проверяет выполнение логирования в middleware."""
    middleware = LogMiddleware()

    handler = mocker.AsyncMock(return_value="ok")
    event = mocker.Mock()
    data: dict[str, Any] = {}

    mock_uuid = str(uuid.UUID("12345678-1234-5678-1234-567812345678"))

    mocker.patch(
        "infrastructure.bot.middlewares.log.uuid4",
        return_value=mock_uuid,
    )
    mocker.patch("infrastructure.bot.middlewares.log.clear_contextvars")
    bind_contextvars_mock = mocker.patch(
        "infrastructure.bot.middlewares.log.bind_contextvars"
    )
    mocker.patch(
        "infrastructure.bot.middlewares.log.monotonic",
        side_effect=[10.0, 10.25],
    )
    logger_info_mock = mocker.patch("infrastructure.bot.middlewares.log.logger.info")

    result = await middleware(handler, event, data)

    assert result == "ok"
    assert data["trace_id"] == mock_uuid
    bind_contextvars_mock.assert_called_once_with(
        service_name="bot-service",
        trace_id=str(mock_uuid),
    )
    handler.assert_awaited_once_with(event, data)
    logger_info_mock.assert_called_once_with(
        "Ответ отправлен",
        duration=250,
    )
