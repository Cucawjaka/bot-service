from collections.abc import AsyncGenerator

import httpx
from dishka import Provider, Scope, provide

from application.interfaces.repositories.chat import IChatRepository
from application.interfaces.repositories.link import ILinkRepository
from config import HTTPClientsConfig
from infrastructure.repositories.chat.rest import ChatRestRepository
from infrastructure.repositories.link.rest import LinkRestRepository
from logger_config import SOURCE_SERVICE_HEADER_NAME


class RestRepositoriesProvider(Provider):
    """Провайдер для разрешения зависимостей, связанный с репозиториями."""

    @provide(scope=Scope.APP)
    async def bot_http_client(
        self, config: HTTPClientsConfig
    ) -> AsyncGenerator[httpx.AsyncClient, None]:
        """Фабрика для создания экземпляра httpx.AsyncClient.

        Args:
            config (HTTPClientsConfig): конфиг с настройками клиентов

        Returns:
            httpx.AsyncClient: экземпляр httpx.AsyncClient.

        """
        client = httpx.AsyncClient(
            base_url=config.scrapper_rest_base_url,
            headers={SOURCE_SERVICE_HEADER_NAME: "bot-service"},
        )

        try:
            yield client
        finally:
            await client.aclose()

    @provide(scope=Scope.APP)
    def rest_link_repository(self, client: httpx.AsyncClient) -> ILinkRepository:
        """Фабрика для создания экземпляра ILinkRepository.

        Returns
            ILinkRepository: экземпляр ILinkRepository.

        """
        return LinkRestRepository(client=client)

    @provide(scope=Scope.APP)
    def rest_chat_repository(self, client: httpx.AsyncClient) -> IChatRepository:
        """Фабрика для создания экземпляра IChatRepository.

        Returns
            IChatRepository: экземпляр IChatRepository.

        """
        return ChatRestRepository(client=client)
