from unittest.mock import call

import pytest
from pytest_mock import AsyncMockType, MockFixture, MockType

import infrastructure.bot.kbds.track_link as kbds
from application.dto.link import LinkDTO
from application.dto.request_context import RequestContextDTO
from errors.application import (
    LinkIsAlreadyTrackedError,
    LinkIsIncorrectError,
    LinkIsNotSupportedError,
)
from infrastructure.bot.handlers.links_track_router import (
    STATE_TO_KBD_MAP,
    STATE_TO_MESSAGE_MAP,
    TrackLinkStates,
    command_back_handler,
    command_cancel_handler,
    command_confirm_handler,
    command_track_handler,
    on_link_input,
    on_tags_input,
    unknown_command_during_track_handler,
)


@pytest.mark.parametrize(
    ("current_state", "expected_state"),
    [
        (TrackLinkStates.waiting_for_link.state, None),
        (TrackLinkStates.waiting_for_tags.state, TrackLinkStates.waiting_for_link),
        (
            TrackLinkStates.waiting_for_confirmation.state,
            TrackLinkStates.waiting_for_tags,
        ),
        ("unknown_state", None),
    ],
    ids=[
        "from_waiting_for_link",
        "from_waiting_for_tags",
        "from_waiting_for_confirmation",
        "unknown_state",
    ],
)
def test_get_previous_state(
    current_state: str | None,
    expected_state: object,
) -> None:
    """Проверяет переход к предыдущему состоянию FSM."""
    assert TrackLinkStates.get_previous_state(current_state) == expected_state


@pytest.mark.asyncio
async def test_command_track_handler(
    mocker: MockFixture,
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет ответ на команду /track."""
    mock_message.text = "/track"
    mock_log_info = mocker.patch(
        "infrastructure.bot.handlers.links_track_router.logger.info"
    )

    await command_track_handler(mock_message, mock_state)

    mock_message.answer.assert_awaited_once_with(
        STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_link.state],
        reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_link.state],
    )
    mock_state.set_state.assert_awaited_once_with(TrackLinkStates.waiting_for_link)
    mock_log_info.assert_called_once_with(
        "Комадна /track получена", command="/track", chat_id=1
    )


@pytest.mark.asyncio
async def test_command_cancel_handler_with_active_state(
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет отмену при активном состоянии."""
    mock_message.text = "/cancel"
    mock_state.get_state.return_value = TrackLinkStates.waiting_for_link.state

    await command_cancel_handler(mock_message, mock_state)

    mock_state.clear.assert_awaited_once()
    mock_message.answer.assert_awaited_once_with(
        "Действие отменено",
        reply_markup=kbds.delete_kbd,
    )


@pytest.mark.asyncio
async def test_command_cancel_handler_without_active_state(
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет ответ /cancel без активного состояния."""
    mock_message.text = "/cancel"
    mock_state.get_state.return_value = None

    await command_cancel_handler(mock_message, mock_state)

    mock_state.clear.assert_not_awaited()
    mock_message.answer.assert_awaited_once_with(
        "Нет активного действия для отмены",
        reply_markup=kbds.delete_kbd,
    )


@pytest.mark.asyncio
async def test_command_back_handler_with_previous_state(
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет возврат к предыдущему шагу."""
    mock_message.text = "/back"
    mock_state.get_state.return_value = TrackLinkStates.waiting_for_confirmation.state

    await command_back_handler(mock_message, mock_state)

    mock_state.set_state.assert_awaited_once_with(TrackLinkStates.waiting_for_tags)
    mock_message.answer.assert_has_awaits(
        [
            call("Вы вернулись к предыдущему шагу", reply_markup=kbds.delete_kbd),
            call(
                STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_tags.state],
                reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_tags.state],
            ),
        ],
    )


@pytest.mark.asyncio
async def test_command_back_handler_without_previous_state(
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет ответ /back, когда предыдущего шага нет."""
    mock_message.text = "/back"
    mock_state.get_state.return_value = TrackLinkStates.waiting_for_link.state

    await command_back_handler(mock_message, mock_state)

    mock_state.set_state.assert_not_awaited()
    mock_message.answer.assert_awaited_once_with(
        "Предыдущего шага нет, используйте /cancel для выхода "
        "или введите ссылку для отслеживания",
        reply_markup=kbds.add_link_kbd,
    )


@pytest.mark.asyncio
async def test_unknown_command_during_track_handler(
    mocker: MockFixture,
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет отмену добавления ссылки при вводе другой команды."""
    mock_message.text = "/unknown"
    mock_log_info = mocker.patch(
        "infrastructure.bot.handlers.links_track_router.logger.info"
    )

    await unknown_command_during_track_handler(mock_message, mock_state)

    mock_state.clear.assert_awaited_once()
    mock_message.answer.assert_awaited_once_with(
        "Действие отменено из-за ввода другой команды",
        reply_markup=kbds.delete_kbd,
    )
    mock_log_info.assert_called_once_with(
        "Сообщение '/unknown' получено",
        command="/unknown",
        chat_id=1,
    )


@pytest.mark.asyncio
async def test_on_link_input(
    mock_message: AsyncMockType,
    mock_state: MockType,
    mock_validate_link_service: MockType,
) -> None:
    """Проверяет обработку ввода ссылки."""
    mock_message.text = "https://github.com"

    await on_link_input(mock_message, mock_state, mock_validate_link_service)

    mock_state.update_data.assert_awaited_once_with(link="https://github.com")
    mock_message.answer.assert_awaited_once_with(
        STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_tags.state],
        reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_tags.state],
    )
    mock_state.set_state.assert_awaited_once_with(TrackLinkStates.waiting_for_tags)


@pytest.mark.asyncio
async def test_on_tags_input_with_skip(
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет обработку кнопки 'Пропустить' для тегов."""
    mock_message.text = kbds.SKIP_TEXT
    mock_state.get_data.return_value = {"link": "https://example.com"}

    await on_tags_input(mock_message, mock_state)

    mock_state.update_data.assert_awaited_once_with(tags=[])
    mock_message.answer.assert_awaited_once_with(
        "Вы добавляете ссылку: https://example.com\nТеги: отсутствуют\n"
        f"{STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_confirmation.state]}",
        reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_confirmation.state],
    )
    mock_state.set_state.assert_awaited_once_with(
        TrackLinkStates.waiting_for_confirmation
    )


@pytest.mark.asyncio
async def test_on_tags_input_with_tags(
    mock_message: AsyncMockType,
    mock_state: MockType,
) -> None:
    """Проверяет обработку ввода тегов."""
    mock_message.text = "work"
    mock_state.get_data.return_value = {"link": "https://example.com"}

    await on_tags_input(mock_message, mock_state)

    mock_state.update_data.assert_awaited_once_with(tags=["work"])
    mock_message.answer.assert_awaited_once_with(
        "Вы добавляете ссылку: https://example.com\n"
        "Теги: work\n"
        f"{STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_confirmation.state]}",
        reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_confirmation.state],
    )
    mock_state.set_state.assert_awaited_once_with(
        TrackLinkStates.waiting_for_confirmation
    )


@pytest.mark.asyncio
async def test_command_confirm_handler(
    mocker: MockFixture,
    mock_message: AsyncMockType,
    mock_state: MockType,
    mock_use_case: MockType,
) -> None:
    """Проверяет успешное добавление ссылки."""
    mock_message.text = "/confirm"
    mock_log_info = mocker.patch(
        "infrastructure.bot.handlers.links_track_router.logger.info"
    )
    mock_state.get_data.return_value = {
        "link": "https://example.com",
        "tags": ["work"],
    }

    await command_confirm_handler(mock_message, mock_state, mock_use_case, "trace_id")

    mock_state.clear.assert_awaited_once()
    mock_use_case.execute.assert_awaited_once_with(
        LinkDTO(
            chat_id=1,
            link="https://example.com",
            tags=["work"],
            filters=[],
        ),
        context=RequestContextDTO(trace_id="trace_id"),
    )
    mock_message.answer.assert_awaited_once_with(
        "Ссылка успешно добавлена",
        reply_markup=kbds.delete_kbd,
    )
    mock_log_info.assert_called_once_with(
        "Команда /confirm получена",
        command="/confirm",
        chat_id=1,
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("error", "expected_message"),
    [
        (LinkIsAlreadyTrackedError("error"), "Ссылка уже отслеживается"),
        (
            LinkIsNotSupportedError("error"),
            "Ссылка не поддерживается для отслеживания",
        ),
        (LinkIsIncorrectError("error"), "Ссылка некорректна"),
    ],
    ids=["already_tracked", "not_supported", "incorrect_link"],
)
async def test_command_confirm_handler_with_expected_errors(
    mocker: MockFixture,
    mock_message: AsyncMockType,
    mock_state: MockType,
    mock_use_case: MockType,
    error: Exception,
    expected_message: str,
) -> None:
    """Проверяет обработку ожидаемых ошибок при добавлении ссылки."""
    mock_message.text = "/confirm"
    mock_state.get_data.return_value = {"link": "https://example.com", "tags": []}
    mock_use_case.execute = mocker.AsyncMock(side_effect=error)

    await command_confirm_handler(mock_message, mock_state, mock_use_case, "trace_id")

    mock_state.clear.assert_awaited_once()
    mock_message.answer.assert_awaited_once_with(
        expected_message,
        reply_markup=kbds.delete_kbd,
    )


@pytest.mark.asyncio
async def test_command_confirm_handler_with_unknown_error(
    mocker: MockFixture,
    mock_message: AsyncMockType,
    mock_state: MockType,
    mock_use_case: MockType,
) -> None:
    """Проверяет обработку неизвестной ошибки при добавлении ссылки."""
    mock_message.text = "/confirm"
    mock_log_exception = mocker.patch(
        "infrastructure.bot.handlers.links_track_router.logger.exception"
    )
    mock_state.get_data.return_value = {"link": "https://example.com", "tags": []}
    mock_use_case.execute = mocker.AsyncMock(side_effect=RuntimeError("error"))

    await command_confirm_handler(mock_message, mock_state, mock_use_case, "trace_id")

    mock_message.answer.assert_awaited_once_with(
        "Ошибка при добавлении ссылки",
        reply_markup=kbds.delete_kbd,
    )
    mock_log_exception.assert_called_once_with(
        "Ошибка при добавлении ссылки",
        error="error",
        chat_id=1,
    )
