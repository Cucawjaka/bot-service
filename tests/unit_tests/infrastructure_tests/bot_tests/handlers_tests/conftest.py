import pytest
from aiogram.fsm.context import FSMContext
from aiogram.types import Chat, Message
from pytest_mock import MockerFixture, MockType


@pytest.fixture
def mock_message(mocker: MockerFixture) -> MockType:
    """Возвращает мок для класса Message."""
    mock_message = mocker.Mock(spec=Message)
    mock_message.answer = mocker.AsyncMock()

    mock_message.chat = mocker.Mock(spec=Chat)
    mock_message.chat.id = 1

    return mock_message


@pytest.fixture
def mock_use_case(mocker: MockerFixture) -> MockType:
    """Возвращает мок для use cases с методом execute()."""
    use_case = mocker.Mock()
    use_case.execute = mocker.AsyncMock()

    return use_case


@pytest.fixture
def mock_state(mocker: MockerFixture) -> MockType:
    """Возвращает мок для FSMContext."""
    state = mocker.Mock(spec=FSMContext)
    state.set_state = mocker.AsyncMock()
    state.get_state = mocker.AsyncMock(return_value=None)
    state.clear = mocker.AsyncMock()
    state.update_data = mocker.AsyncMock()
    state.get_data = mocker.AsyncMock(return_value={})

    return state


@pytest.fixture
def mock_validate_link_service(mocker: MockerFixture) -> MockType:
    """Возвращает мок для ValidateLinkServise."""
    validate_link_service = mocker.Mock()
    validate_link_service.is_valid = mocker.Mock(return_value=True)

    return validate_link_service
