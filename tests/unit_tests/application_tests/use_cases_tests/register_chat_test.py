import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.request_context import RequestContextDTO
from application.use_cases.register_chat import RegisterChatUseCase
from errors.application import ChatIsAlreadyRegisterError, IntegrationError


@pytest.mark.asyncio
async def test_execute(
    mocker: MockerFixture,
    register_chat_use_case: RegisterChatUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет работу метода execute() и логирование успешной операции."""
    logger_info_mock = mocker.patch("application.use_cases.register_chat.logger.info")

    await register_chat_use_case.execute(1, context)

    logger_info_mock.assert_called_once_with(
        "Чат усппешно зарегестрирован",
        chat_id=1,
    )


@pytest.mark.asyncio
async def test_execute_with_chat_is_already_register_error(
    mocker: MockerFixture,
    mock_chat_repository: AsyncMockType,
    register_chat_use_case: RegisterChatUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет обработку исключения ChatIsAlreadyRegisterError выше."""
    logger_info_mock = mocker.patch("application.use_cases.register_chat.logger.info")
    mock_chat_repository.register.side_effect = ChatIsAlreadyRegisterError("error")

    await register_chat_use_case.execute(1, context)

    logger_info_mock.assert_called_once_with(
        "Чат уже зарегестрирован", chat_id=1, error="error"
    )


@pytest.mark.asyncio
async def test_execute_with_integration_error(
    mock_chat_repository: AsyncMockType,
    register_chat_use_case: RegisterChatUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения NotFoundError выше."""
    mock_chat_repository.register.side_effect = IntegrationError("error")

    with pytest.raises(IntegrationError, match="error"):
        await register_chat_use_case.execute(1, context)
