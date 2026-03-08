import pytest
from pytest_mock import AsyncMockType

from application.dto.link import GetLinksDTO, LinkDTO
from application.dto.request_context import RequestContextDTO
from application.use_cases.list_links import ListLinksUseCase
from errors.application import IntegrationError, NotFoundError

input_data = GetLinksDTO(chat_id=1, tags=["work"])


@pytest.mark.asyncio
async def test_execute(
    mock_link_repository: AsyncMockType,
    list_links_use_case: ListLinksUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет работу метода execute() и фильтрацию по тегам."""
    mock_link_repository.get_all.return_value = [
        LinkDTO(1, "example.com", ["work", "not work"], filters=[]),
        LinkDTO(1, "example.ru", ["not work"], filters=[]),
        LinkDTO(1, "example.org", ["work", "megawork"], filters=[]),
    ]

    result = await list_links_use_case.execute(input_data, context)

    assert result == [
        LinkDTO(1, "example.com", ["work", "not work"], filters=[]),
        LinkDTO(1, "example.org", ["work", "megawork"], filters=[]),
    ]


@pytest.mark.asyncio
async def test_execute_without_tags(
    mock_link_repository: AsyncMockType,
    list_links_use_case: ListLinksUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет работу метода execute() без фильтрации по тегам."""
    input_data = GetLinksDTO(chat_id=1, tags=[])

    mock_link_repository.get_all.return_value = [
        LinkDTO(1, "example.com", ["work", "not work"], filters=[]),
        LinkDTO(1, "example.ru", ["not work"], filters=[]),
        LinkDTO(1, "example.org", ["work", "megawork"], filters=[]),
    ]

    result = await list_links_use_case.execute(input_data, context)

    assert result == [
        LinkDTO(1, "example.com", ["work", "not work"], filters=[]),
        LinkDTO(1, "example.ru", ["not work"], filters=[]),
        LinkDTO(1, "example.org", ["work", "megawork"], filters=[]),
    ]


@pytest.mark.asyncio
async def test_execute_with_integration_error(
    mock_link_repository: AsyncMockType,
    list_links_use_case: ListLinksUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения IntegrationError выше."""
    mock_link_repository.get_all.side_effect = IntegrationError("error")

    with pytest.raises(IntegrationError, match="error"):
        await list_links_use_case.execute(input_data, context)


@pytest.mark.asyncio
async def test_execute_with_not_found_error(
    mock_link_repository: AsyncMockType,
    list_links_use_case: ListLinksUseCase,
    context: RequestContextDTO,
) -> None:
    """Проверяет пробрасывание исключения NotFoundError выше."""
    mock_link_repository.get_all.side_effect = NotFoundError("error")

    with pytest.raises(NotFoundError, match="error"):
        await list_links_use_case.execute(input_data, context)
