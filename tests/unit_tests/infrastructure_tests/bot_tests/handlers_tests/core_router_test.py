import pytest
from pytest_mock import AsyncMockType, MockFixture, MockType

from infrastructure.bot.handlers.core_router import (
    command_help_handler,
    command_start_handler,
    unknown_command_handler,
)


@pytest.mark.asyncio
async def test_command_start_handler(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет ответ на команду /start."""
    mock_log_info = mocker.patch("infrastructure.bot.handlers.core_router.logger.info")

    await command_start_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with(
        "Добро пожаловать! Это бот который будет помогать вам отслеживать уведомления. "
        " Используйте /help чтобы посмотреть доступные команды"
    )
    mock_log_info.assert_called_once_with(
        "Команда /start получена", command="start", chat_id=1
    )


@pytest.mark.asyncio
async def test_command_start_handler_with_error(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет ответ на команду /start при возникновении ошибки."""
    mock_log_exception = mocker.patch(
        "infrastructure.bot.handlers.core_router.logger.exception"
    )
    mock_use_case.execute = mocker.AsyncMock(side_effect=RuntimeError("error"))

    await command_start_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_any_call("Ошибка при регистрации чата")
    mock_log_exception.assert_called_once_with(
        "Ошибка при регистрации чата", error="error", chat_id=1
    )


@pytest.mark.asyncio
async def test_command_help_handler(
    mocker: MockFixture,
    mock_message: AsyncMockType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Проверяет ответ на команду /help."""
    mock_log_info = mocker.patch("infrastructure.bot.handlers.core_router.logger.info")
    monkeypatch.setattr(
        "infrastructure.bot.handlers.core_router.COMMANDS",
        [
            {
                "command": "help",
                "description": "Получение справки по доступным командам",
            },
        ],
    )

    await command_help_handler(mock_message)

    mock_message.answer.assert_awaited_once_with(
        "Доступные команды:\n/help: Получение справки по доступным командам"
    )
    mock_log_info.assert_called_once_with(
        "Комадна /help получена", command="help", chat_id=1
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("command", "expected_message"),
    [
        (
            "unknown",
            (
                "Неизвестная команда unknown, используйте /help, "
                "чтобы просмотреть список доступных команд"
            ),
        ),
        (
            None,
            (
                "Неподдерживаемый тип сообщения, используйте /help, "
                "чтобы просмотреть список доступных команд"
            ),
        ),
    ],
    ids=["unknown_command", "unsupported_message_type"],
)
async def test_unknown_command_handler(
    mocker: MockFixture,
    mock_message: AsyncMockType,
    command: str | None,
    expected_message: str,
) -> None:
    """Проверяет ответ на неизвестную команду."""
    mock_log_info = mocker.patch("infrastructure.bot.handlers.core_router.logger.info")

    mock_message.text = command

    await unknown_command_handler(mock_message)

    mock_message.answer.assert_awaited_once_with(expected_message)
    mock_log_info.assert_called_once_with(
        "Получена неизвестная команда", command=command, chat_id=1
    )
