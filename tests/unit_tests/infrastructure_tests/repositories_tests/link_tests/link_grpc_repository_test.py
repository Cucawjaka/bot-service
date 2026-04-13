import grpc
import pytest
from pytest_mock import AsyncMockType, MockerFixture

import infrastructure.grpc.protos.scrapper_service.srcapper_service_pb2 as pb2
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
from infrastructure.repositories.link.grpc import LinkRestRepository
from infrastructure.schemas.schemas import ApiErrorResponse
from logger_config import TRACE_HEADER_NAME

link_dto = LinkDTO(1, "https://example.com", ["work"], [])
link_to_delete_dto = LinkToDeleteDTO(1, "https://example.com")


@pytest.mark.asyncio
async def test_add(
    mock_scrapper_grpc_client: AsyncMockType,
    link_grpc_repository: LinkRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет успешное добавление ссылки."""
    await link_grpc_repository.add(link_dto, context)

    mock_scrapper_grpc_client.TrackLink.assert_awaited_once_with(
        pb2.AddLinkRequest(
            link=link_dto.link,
            tags=link_dto.tags,
            filters=link_dto.filters,
            chat_id=link_dto.chat_id,
        ),
        metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("api_code", "error"),
    [
        (ApiErrorCode.LINK_NOT_SUPPORTED.value, LinkIsNotSupportedError),
        (ApiErrorCode.LINK_INCORRECT.value, LinkIsIncorrectError),
        (ApiErrorCode.VALIDATION_ERROR.value, IntegrationError),
        ("unknown", IntegrationError),
    ],
)
async def test_add_invalid_argument_error_mapping(
    mocker: MockerFixture,
    mock_scrapper_grpc_client: AsyncMockType,
    link_grpc_repository: LinkRestRepository,
    context: RequestContextDTO,
    api_code: str,
    error: type[Exception],
) -> None:
    """Проверяет маппинг ошибок при INVALID_ARGUMENT с details."""
    details = ApiErrorResponse(
        description="test",
        code=api_code,
        exception_name="ValidationError",
        exception_message="test",
        stacktrace=[],
    ).model_dump_json(by_alias=True)

    mock_scrapper_grpc_client.TrackLink.side_effect = grpc.aio.AioRpcError(
        grpc.StatusCode.INVALID_ARGUMENT,
        mocker.Mock(),
        mocker.Mock(),
        details,
        None,
    )

    with pytest.raises(error):
        await link_grpc_repository.add(link_dto, context)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (grpc.StatusCode.NOT_FOUND, ChatDoesNotExistError),
        (grpc.StatusCode.ALREADY_EXISTS, LinkIsAlreadyTrackedError),
        (grpc.StatusCode.INTERNAL, IntegrationError),
    ],
)
async def test_add_status_error_mapping(
    mocker: MockerFixture,
    mock_scrapper_grpc_client: AsyncMockType,
    link_grpc_repository: LinkRestRepository,
    context: RequestContextDTO,
    status_code: grpc.StatusCode,
    error: type[Exception],
) -> None:
    """Проверяет маппинг ошибок при добавлении ссылки."""
    mock_scrapper_grpc_client.TrackLink.side_effect = grpc.aio.AioRpcError(
        status_code, mocker.Mock(), mocker.Mock(), "test", None
    )

    with pytest.raises(error):
        await link_grpc_repository.add(link_dto, context)


@pytest.mark.asyncio
async def test_delete(
    mock_scrapper_grpc_client: AsyncMockType,
    link_grpc_repository: LinkRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет успешное удаление ссылки."""
    await link_grpc_repository.delete(link_to_delete_dto, context)

    mock_scrapper_grpc_client.UntrackLink.assert_awaited_once_with(
        pb2.RemoveLinkRequest(
            link=link_to_delete_dto.link, chat_id=link_to_delete_dto.chat_id
        ),
        metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (grpc.StatusCode.INVALID_ARGUMENT, IntegrationError),
        (grpc.StatusCode.NOT_FOUND, NotFoundError),
        (grpc.StatusCode.INTERNAL, IntegrationError),
    ],
)
async def test_delete_error_mapping(
    mocker: MockerFixture,
    mock_scrapper_grpc_client: AsyncMockType,
    link_grpc_repository: LinkRestRepository,
    context: RequestContextDTO,
    status_code: grpc.StatusCode,
    error: type[Exception],
) -> None:
    """Проверяет маппинг ошибок при удалении ссылки."""
    mock_scrapper_grpc_client.UntrackLink.side_effect = grpc.aio.AioRpcError(
        status_code, mocker.Mock(), mocker.Mock(), "test", None
    )

    with pytest.raises(error):
        await link_grpc_repository.delete(link_to_delete_dto, context)


@pytest.mark.asyncio
async def test_get_all(
    mocker: MockerFixture,
    mock_scrapper_grpc_client: AsyncMockType,
    link_grpc_repository: LinkRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет получение списка ссылок."""
    response = mocker.Mock(spec=pb2.ListLinksResponse)
    response.links = [
        pb2.LinkResponse(url="https://example.com", tags=["work"], filters=["new"]),
        pb2.LinkResponse(url="https://github.com", tags=[], filters=[]),
    ]
    mock_scrapper_grpc_client.GetTrackedLinks.return_value = response

    result = await link_grpc_repository.get_all(1, context)

    assert result == [
        LinkDTO(chat_id=1, link="https://example.com", tags=["work"], filters=["new"]),
        LinkDTO(chat_id=1, link="https://github.com", tags=[], filters=[]),
    ]
    mock_scrapper_grpc_client.GetTrackedLinks.assert_awaited_once_with(
        pb2.ChatInfo(chat_id=1),
        metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (grpc.StatusCode.INVALID_ARGUMENT, IntegrationError),
        (grpc.StatusCode.NOT_FOUND, ChatDoesNotExistError),
        (grpc.StatusCode.INTERNAL, IntegrationError),
    ],
)
async def test_get_all_error_mapping(
    mocker: MockerFixture,
    mock_scrapper_grpc_client: AsyncMockType,
    link_grpc_repository: LinkRestRepository,
    context: RequestContextDTO,
    status_code: grpc.StatusCode,
    error: type[Exception],
) -> None:
    """Проверяет маппинг ошибок при получении списка ссылок."""
    mock_scrapper_grpc_client.GetTrackedLinks.side_effect = grpc.aio.AioRpcError(
        status_code, mocker.Mock(), mocker.Mock(), "test", None
    )

    with pytest.raises(error):
        await link_grpc_repository.get_all(1, context)
