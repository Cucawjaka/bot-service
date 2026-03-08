import httpx
import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.link import LinkDTO, LinkToDeleteDTO
from application.dto.request_context import RequestContextDTO
from errors.application import (
    ChatDoesNotExistError,
    IntegrationError,
    LinkIsAlreadyTrackedError,
    LinkIsIncorrectError,
    LinkIsNotSupportedError,
    NotFoundError,
)
from infrastructure.enums.api_error_codes import ApiErrorCode
from infrastructure.repositories.link.rest import LinkRestRepository

link_dto = LinkDTO(1, "example.com", ["work"], [])
link_to_delete_dto = LinkToDeleteDTO(1, "example.com")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (200, None),
        (404, ChatDoesNotExistError),
        (409, LinkIsAlreadyTrackedError),
        (500, IntegrationError),
    ],
)
async def test_add(
    mocker: MockerFixture,
    mock_httpx_client: AsyncMockType,
    link_rest_repository: LinkRestRepository,
    context: RequestContextDTO,
    status_code: int,
    error: type[Exception] | None,
) -> None:
    """Проверяет обработку разных кодов ответа."""
    http_response = mocker.Mock()
    http_response.status_code = status_code
    mock_httpx_client.post.return_value = http_response

    if not error:
        await link_rest_repository.add(link_dto, context)
    else:
        with pytest.raises(error):
            await link_rest_repository.add(link_dto, context)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("api_code", "expected_exc"),
    [
        (
            ApiErrorCode.LINK_NOT_SUPPORTED.value,
            LinkIsNotSupportedError,
        ),
        (
            ApiErrorCode.LINK_INCORRECT.value,
            LinkIsIncorrectError,
        ),
        (
            ApiErrorCode.VALIDATION_ERROR.value,
            IntegrationError,
        ),
        (
            "test",
            IntegrationError,
        ),
    ],
)
async def test_add_400_error_code_mapping(
    mocker: MockerFixture,
    mock_httpx_client: AsyncMockType,
    link_rest_repository: LinkRestRepository,
    context: RequestContextDTO,
    api_code: str,
    expected_exc: type[Exception],
) -> None:
    """Проверяет маппинг error.code при status_code=400."""
    http_response = mocker.Mock()
    http_response.status_code = 400

    http_response.json.return_value = {
        "description": "test",
        "code": api_code,
        "exceptionName": "test",
        "exceptionMessage": "test",
        "stacktrace": [],
    }

    mock_httpx_client.post.return_value = http_response

    with pytest.raises(expected_exc):
        await link_rest_repository.add(link_dto, context)


@pytest.mark.asyncio
async def test_add_with_request_error(
    mock_httpx_client: AsyncMockType,
    link_rest_repository: LinkRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет обработку ошибок запроса."""
    mock_httpx_client.post.side_effect = httpx.RequestError("error")

    with pytest.raises(IntegrationError, match="error"):
        await link_rest_repository.add(link_dto, context)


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
async def test_get_all(
    mocker: MockerFixture,
    mock_httpx_client: AsyncMockType,
    link_rest_repository: LinkRestRepository,
    context: RequestContextDTO,
    status_code: int,
    error: type[Exception] | None,
) -> None:
    """Проверяет обработку разных кодов ответа."""
    http_response = mocker.MagicMock()
    http_response.status_code = status_code
    mock_httpx_client.get.return_value = http_response

    if not error:
        await link_rest_repository.get_all(1, context)
    else:
        with pytest.raises(error):
            await link_rest_repository.get_all(1, context)


@pytest.mark.asyncio
async def test_get_all_with_request_error(
    mock_httpx_client: AsyncMockType,
    link_rest_repository: LinkRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет обработку ошибок запроса."""
    mock_httpx_client.get.side_effect = httpx.RequestError("error")

    with pytest.raises(IntegrationError, match="error"):
        await link_rest_repository.get_all(1, context)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (200, None),
        (400, IntegrationError),
        (404, NotFoundError),
        (500, IntegrationError),
    ],
)
async def test_delete(
    mocker: MockerFixture,
    mock_httpx_client: AsyncMockType,
    link_rest_repository: LinkRestRepository,
    context: RequestContextDTO,
    status_code: int,
    error: type[Exception],
) -> None:
    """Проверяет обработку разных кодов ответа."""
    http_response = mocker.Mock()
    http_response.status_code = status_code
    mock_httpx_client.request.return_value = http_response

    if not error:
        await link_rest_repository.delete(link_to_delete_dto, context)
    else:
        with pytest.raises(error):
            await link_rest_repository.delete(link_to_delete_dto, context)


@pytest.mark.asyncio
async def test_delete_with_request_error(
    mock_httpx_client: AsyncMockType,
    link_rest_repository: LinkRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет обработку ошибок запроса."""
    mock_httpx_client.request.side_effect = httpx.RequestError("error")

    with pytest.raises(IntegrationError, match="error"):
        await link_rest_repository.delete(link_to_delete_dto, context)
