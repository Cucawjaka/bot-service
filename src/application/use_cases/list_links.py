from application.dto.link import GetLinksDTO, LinkDTO
from application.dto.request_context import RequestContextDTO
from application.interfaces.repositories.link import ILinkRepository


class ListLinksUseCase:
    """Use case для получения списка отслеживаемых ссылок."""

    def __init__(self, link_repository: ILinkRepository) -> None:
        self._link_repository = link_repository

    async def execute(
        self, get_links_dto: GetLinksDTO, context: RequestContextDTO
    ) -> list[LinkDTO]:
        """Получить список отслеживаемых ссылок.

        Args:
            get_links_dto (GetLinksDTO): DTO с параметрами для получения ссылок.
            context (RequestContextDTO): контекст запроса.

        Returns:
            list[str]: Список отслеживаемых ссылок.

        Raises:
            ChatDoesNotExistError: при попытке получить список ссылок для чата, который
                не существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        links: list[LinkDTO] = await self._link_repository.get_all(
            get_links_dto.chat_id, context=context
        )

        if get_links_dto.tags:
            filtred_links = [
                link if set(get_links_dto.tags).intersection(set(link.tags)) else None
                for link in links
            ]
            return [link for link in filtred_links if link is not None]
        return links
