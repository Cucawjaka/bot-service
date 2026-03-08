import pytest
from pytest_mock import AsyncMockType, MockerFixture

from application.dto.link import LinkToDeleteDTO
from application.dto.request_context import RequestContextDTO
from application.use_cases.untrack_link import UntrackLinkUseCase
from errors.application import IntegrationError, NotFoundError

input_data = LinkToDeleteDTO(1, "example.com")


@pytest.mark.asyncio
async def test_execute(
    mocker: MockerFixture,
    untrack_link_use_case: UntrackLinkUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет работу метода execute() и логирование успешной операции."""
    logger_info_mock = mocker.patch("application.use_cases.untrack_link.logger.info")

    await untrack_link_use_case.execute(input_data, context)

    logger_info_mock.assert_called_once_with(
        "Пользователь успешно отписался от ссылки", chat_id=1, link="example.com"
    )


@pytest.mark.asyncio
async def test_execute_with_integration_error(
    mock_link_repository: AsyncMockType,
    untrack_link_use_case: UntrackLinkUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения IntegrationError выше."""
    mock_link_repository.delete.side_effect = IntegrationError("error")

    with pytest.raises(IntegrationError, match="error"):
        await untrack_link_use_case.execute(input_data, context)


@pytest.mark.asyncio
async def test_execute_with_not_found_error(
    mock_link_repository: AsyncMockType,
    untrack_link_use_case: UntrackLinkUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения NotFoundError выше."""
    mock_link_repository.delete.side_effect = NotFoundError("error")

    with pytest.raises(NotFoundError, match="error"):
        await untrack_link_use_case.execute(input_data, context)
