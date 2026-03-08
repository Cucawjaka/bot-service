import pytest
from pytest_mock import AsyncMockType, MockFixture, MockType

from application.dto.link import LinkDTO
from errors.application import ChatDoesNotExistError, NotFoundError
from infrastructure.bot.handlers.links_router import (
    list_links_handler,
    untrack_link_handler,
)


@pytest.mark.asyncio
async def test_untrack_link_handler(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет ответ на команду /untrack."""
    mock_message.text = "/untrack example.com"
    mock_log_info = mocker.patch("infrastructure.bot.handlers.links_router.logger.info")

    await untrack_link_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with("Ссылка успешно удалена")
    mock_log_info.assert_called_once_with(
        "Команда /untrack получена", command="untrack", chat_id=1
    )


@pytest.mark.asyncio
async def test_untrack_link_handler_with_not_found_error(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет обработку ошибки NotFoundError."""
    mock_message.text = "/untrack example.com"

    mock_use_case.execute = mocker.AsyncMock(side_effect=NotFoundError("error"))

    await untrack_link_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with(
        "Чат не зарегистрирован или ссылка не отслеживается"
    )


@pytest.mark.asyncio
async def test_untrack_link_handler_with_value_error(
    mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет обработку ошибки ValueError."""
    mock_message.text = "/untrack"

    await untrack_link_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with(
        "Неверный формат команды. Используйте: /untrack <ссылка>"
    )


@pytest.mark.asyncio
async def test_untrack_link_handler_with_error(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет ответ на команду /untrack при возникновении неизвестной ошибки."""
    mock_log_exception = mocker.patch(
        "infrastructure.bot.handlers.links_router.logger.exception"
    )
    mock_message.text = "/untrack example.com"

    mock_use_case.execute = mocker.AsyncMock(side_effect=RuntimeError("error"))

    await untrack_link_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with("Ошибка при удалении ссылки")
    mock_log_exception.assert_called_once_with(
        "Ошибка при удалении ссылки", error="error", chat_id=1
    )


@pytest.mark.asyncio
async def test_list_links_handler(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет ответ на команду /list."""
    mock_message.text = "/list"
    mock_log_info = mocker.patch("infrastructure.bot.handlers.links_router.logger.info")

    mock_use_case.execute.return_value = [
        LinkDTO(1, "example.com", [], []),
        LinkDTO(2, "example.ru", [], []),
    ]

    await list_links_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with(
        "Отслеживаемые ссылки:\nexample.com\nexample.ru"
    )
    mock_log_info.assert_called_once_with(
        "Команда /list получена", command="list", chat_id=1
    )


@pytest.mark.asyncio
async def test_list_links_handler_with_empty_answer(
    mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет ответ на команду /list, если у пользователя нет ослеживаемых ссылок."""
    mock_message.text = "/list"

    mock_use_case.execute.return_value = []

    await list_links_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with("Нет отслеживаемых ссылок")


@pytest.mark.asyncio
async def test_list_links_handler_with_chat_does_not_exist_error(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет обработку ошибки ChatDoesNotExistError."""
    mock_message.text = "/list"

    mock_use_case.execute = mocker.AsyncMock(side_effect=ChatDoesNotExistError("error"))

    await list_links_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with(
        "Чат не зарегистрирован, используйте команду /start"
    )


@pytest.mark.asyncio
async def test_list_links_handler_with_error(
    mocker: MockFixture, mock_message: AsyncMockType, mock_use_case: MockType
) -> None:
    """Проверяет ответ на команду /list при возникновении неизвестной ошибки."""
    mock_log_exception = mocker.patch(
        "infrastructure.bot.handlers.links_router.logger.exception"
    )
    mock_message.text = "/list"

    mock_use_case.execute = mocker.AsyncMock(side_effect=RuntimeError("error"))

    await list_links_handler(mock_message, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with("Ошибка при получении списка ссылок")
    mock_log_exception.assert_called_once_with(
        "Ошибка при получении списка ссылок", error="error", chat_id=1
    )
