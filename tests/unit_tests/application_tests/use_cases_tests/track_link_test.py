import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.link import LinkDTO
from application.dto.request_context import RequestContextDTO
from application.use_cases.track_link import TrackLinkUseCase
from errors.application import (
    ChatDoesNotExistError,
    IntegrationError,
    LinkIsAlreadyTrackedError,
)

input_data = LinkDTO(1, "example.com", ["work"], [])
context = RequestContextDTO(trace_id="test")


@pytest.mark.asyncio
async def test_execute(
    mocker: MockerFixture,
    track_link_use_case: TrackLinkUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет работу метода execute() и логирование успешной операции."""
    logger_info_mock = mocker.patch("application.use_cases.track_link.logger.info")

    await track_link_use_case.execute(input_data, context)

    logger_info_mock.assert_called_once_with(
        "Ссылка успешно отслеживается", chat_id=1, link="example.com"
    )


@pytest.mark.asyncio
async def test_execute_with_integration_error(
    mock_link_repository: AsyncMockType,
    track_link_use_case: TrackLinkUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения IntegrationError выше."""
    mock_link_repository.add.side_effect = IntegrationError("error")

    with pytest.raises(IntegrationError, match="error"):
        await track_link_use_case.execute(input_data, context)


@pytest.mark.asyncio
async def test_execute_chat_does_not_exist_error(
    mock_link_repository: AsyncMockType,
    track_link_use_case: TrackLinkUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения ChatDoesNotExistError выше."""
    mock_link_repository.add.side_effect = ChatDoesNotExistError("error")

    with pytest.raises(ChatDoesNotExistError, match="error"):
        await track_link_use_case.execute(input_data, context)


@pytest.mark.asyncio
async def test_execute_with_link_is_already_tracked_error(
    mock_link_repository: AsyncMockType,
    track_link_use_case: TrackLinkUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения LinkIsAlreadyTrackedError выше."""
    mock_link_repository.add.side_effect = LinkIsAlreadyTrackedError("error")

    with pytest.raises(LinkIsAlreadyTrackedError, match="error"):
        await track_link_use_case.execute(input_data, context)
