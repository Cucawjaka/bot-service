import grpc
import pytest
from google.protobuf.empty_pb2 import Empty
from pytest_mock import MockerFixture, MockType

import infrastructure.grpc.protos.bot_service.bot_service_pb2 as pb2
from application.dto.link import LinkUpdatedDTO
from infrastructure.enums.api_error_codes import ApiErrorCode
from infrastructure.grpc_server.servicer import BotServiceServicer
from infrastructure.schemas.schemas import ApiErrorResponse


@pytest.mark.asyncio
async def test_process_update(
    mock_context: MockType,
    mock_use_case: MockType,
    mocker: MockerFixture,
) -> None:
    """Проверяет успешную обработку обновления ссылки."""
    logger_info_mock = mocker.patch("infrastructure.grpc_server.servicer.logger.info")
    request = pb2.LinkUpdate(
        id="1",
        url="https://example.com",
        description="updated",
        tg_chat_ids=[1, 2],
    )

    result = await BotServiceServicer()._process_update(
        request=request,
        context=mock_context,
        use_case=mock_use_case,
    )

    assert isinstance(result, Empty)
    logger_info_mock.assert_called_once_with("Получено обновление по ссылке")
    mock_use_case.execute.assert_awaited_once_with(
        LinkUpdatedDTO(
            link_id="1",
            url="https://example.com",
            description="updated",
            tg_chat_ids=[1, 2],
        )
    )
    mock_context.abort.assert_not_awaited()


@pytest.mark.asyncio
async def test_process_update_with_invalid_request(
    mock_context: MockType,
    mock_use_case: MockType,
    mocker: MockerFixture,
) -> None:
    """Проверяет обработку ошибки валидации входного запроса."""
    logger_exception_mock = mocker.patch(
        "infrastructure.grpc_server.servicer.logger.exception"
    )
    request = pb2.LinkUpdate(
        id="1",
        url="not-url",
        description="updated",
        tg_chat_ids=[1],
    )

    await BotServiceServicer()._process_update(
        request=request,
        context=mock_context,
        use_case=mock_use_case,
    )

    logger_exception_mock.assert_called_once()
    mock_use_case.execute.assert_not_awaited()
    mock_context.abort.assert_awaited_once()

    status_code = mock_context.abort.await_args.args[0]
    details = mock_context.abort.await_args.kwargs["details"]
    error = ApiErrorResponse.model_validate_json(details)

    assert status_code == grpc.StatusCode.INVALID_ARGUMENT
    assert error.code == ApiErrorCode.VALIDATION_ERROR.value
    assert error.description == "Некорректные параметры запроса"
    assert error.exception_name == "ValidationError"


@pytest.mark.asyncio
async def test_process_update_with_unhandled_error(
    mock_context: MockType,
    mock_use_case: MockType,
    mocker: MockerFixture,
) -> None:
    """Проверяет обработку непредвиденной ошибки."""
    logger_exception_mock = mocker.patch(
        "infrastructure.grpc_server.servicer.logger.exception"
    )
    request = pb2.LinkUpdate(
        id="1",
        url="https://example.com",
        description="updated",
        tg_chat_ids=[1],
    )

    mock_use_case.execute.side_effect = RuntimeError("boom")

    await BotServiceServicer()._process_update(
        request=request,
        context=mock_context,
        use_case=mock_use_case,
    )

    logger_exception_mock.assert_called_once()
    mock_context.abort.assert_awaited_once_with(
        grpc.StatusCode.INTERNAL,
        "internal server error",
    )
