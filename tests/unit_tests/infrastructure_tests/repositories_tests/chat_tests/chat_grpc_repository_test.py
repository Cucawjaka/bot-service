import grpc
import pytest
from pytest_mock import AsyncMockType, MockerFixture

import infrastructure.grpc.protos.scrapper_service.srcapper_service_pb2 as pb2
from application.dto.request_context import RequestContextDTO
from errors.application import (
    ChatDoesNotExistError,
    ChatIsAlreadyRegisterError,
    IntegrationError,
)
from infrastructure.repositories.chat.grpc import ChatRestRepository
from logger_config import TRACE_HEADER_NAME


@pytest.mark.asyncio
async def test_register(
    mock_scrapper_grpc_client: AsyncMockType,
    chat_grpc_repository: ChatRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет успешную регистрацию чата."""
    await chat_grpc_repository.register(1, context)

    mock_scrapper_grpc_client.RegisterChat.assert_awaited_once_with(
        pb2.ChatInfo(chat_id=1),
        metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status_code", "error"),
    [
        (grpc.StatusCode.INVALID_ARGUMENT, IntegrationError),
        (grpc.StatusCode.ALREADY_EXISTS, ChatIsAlreadyRegisterError),
        (grpc.StatusCode.INTERNAL, IntegrationError),
    ],
)
async def test_register_error_mapping(
    mocker: MockerFixture,
    mock_scrapper_grpc_client: AsyncMockType,
    chat_grpc_repository: ChatRestRepository,
    context: RequestContextDTO,
    status_code: grpc.StatusCode,
    error: type[Exception],
) -> None:
    """Проверяет маппинг ошибок при регистрации чата."""
    mock_scrapper_grpc_client.RegisterChat.side_effect = grpc.aio.AioRpcError(
        status_code, mocker.Mock(), mocker.Mock(), "test", None
    )

    with pytest.raises(error):
        await chat_grpc_repository.register(1, context)


@pytest.mark.asyncio
async def test_delete(
    mock_scrapper_grpc_client: AsyncMockType,
    chat_grpc_repository: ChatRestRepository,
    context: RequestContextDTO,
) -> None:
    """Проверяет успешное удаление чата."""
    await chat_grpc_repository.delete(1, context)

    mock_scrapper_grpc_client.DeleteChat.assert_awaited_once_with(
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
async def test_delete_error_mapping(
    mocker: MockerFixture,
    mock_scrapper_grpc_client: AsyncMockType,
    chat_grpc_repository: ChatRestRepository,
    context: RequestContextDTO,
    status_code: grpc.StatusCode,
    error: type[Exception],
) -> None:
    """Проверяет маппинг ошибок при удалении чата."""
    mock_scrapper_grpc_client.DeleteChat.side_effect = grpc.aio.AioRpcError(
        status_code, mocker.Mock(), mocker.Mock(), "test", None
    )

    with pytest.raises(error):
        await chat_grpc_repository.delete(1, context)
