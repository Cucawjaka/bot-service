import httpx
import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.request_context import RequestContextDTO
from errors.application import (
    ChatDoesNotExistError,
    ChatIsAlreadyRegisterError,
    IntegrationError,
)
from infrastructure.repositories.chat.rest import ChatRestRepository


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (200, None),
        (400, IntegrationError),
        (409, ChatIsAlreadyRegisterError),
        (500, IntegrationError),
    ],
)
async def test_register(
    mocker: MockerFixture,
    mock_httpx_client: AsyncMockType,
    chat_rest_repository: ChatRestRepository,
    context: RequestContextDTO,
    status_code: int,
    error: type[Exception] | None,
) -> None:
    """Проверяет обработку разных кодов ответа."""
    http_response = mocker.Mock()
    http_response.status_code = status_code
    mock_httpx_client.post.return_value = http_response

    if not error:
        await chat_rest_repository.register(1, context)
    else:
        with pytest.raises(error):
            await chat_rest_repository.register(1, context)


@pytest.mark.asyncio
async def test_register_with_request_error(
    mock_httpx_client: AsyncMockType,
    chat_rest_repository: ChatRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет обработку ошибок запроса."""
    mock_httpx_client.post.side_effect = httpx.RequestError("error")

    with pytest.raises(IntegrationError, match="error"):
        await chat_rest_repository.register(1, context)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (200, None),
        (400, IntegrationError),
        (404, ChatDoesNotExistError),
        (500, IntegrationError),
    ],
)
async def test_delete(
    mocker: MockerFixture,
    mock_httpx_client: AsyncMockType,
    chat_rest_repository: ChatRestRepository,
    context: RequestContextDTO,
    status_code: int,
    error: type[Exception],
) -> None:
    """Проверяет обработку разных кодов ответа."""
    http_response = mocker.Mock()
    http_response.status_code = status_code
    mock_httpx_client.delete.return_value = http_response

    if not error:
        await chat_rest_repository.delete(1, context)
    else:
        with pytest.raises(error):
            await chat_rest_repository.delete(1, context)


@pytest.mark.asyncio
async def test_delete_with_request_error(
    mock_httpx_client: AsyncMockType,
    chat_rest_repository: ChatRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет обработку ошибок запроса."""
    mock_httpx_client.delete.side_effect = httpx.RequestError("error")

    with pytest.raises(IntegrationError, match="error"):
        await chat_rest_repository.delete(1, context)
