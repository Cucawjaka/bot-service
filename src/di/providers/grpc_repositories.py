from collections.abc import AsyncGenerator

import grpc
from dishka import Provider, Scope, provide

import infrastructure.grpc.protos.scrapper_service.srcapper_service_pb2_grpc as pb2_grpc
from application.interfaces.repositories.chat import IChatRepository
from application.interfaces.repositories.link import ILinkRepository
from config import HTTPClientsConfig
from infrastructure.repositories.chat.grpc import ChatRestRepository
from infrastructure.repositories.link.grpc import LinkRestRepository


class GRPCRepositoriesProvider(Provider):
    """Провайдер для разрешения зависимостей, связанный с репозиториями."""

    @provide(scope=Scope.APP)
    async def bot_grpc_client(
        self, config: HTTPClientsConfig
    ) -> AsyncGenerator[pb2_grpc.ScrapperServiceStub, None]:
        """Фабрика для создания экземпляра ScrapperServiceStub для gRPC.

        Args:
            config (HTTPClientsConfig): конфиг с настройками клиентов

        Returns:
            ScrapperServiceStub: экземпляр ScrapperServiceStub.

        """
        channel = grpc.aio.insecure_channel(config.scrapper_grpc_endpoint)
        stub = pb2_grpc.ScrapperServiceStub(channel)

        try:
            yield stub
        finally:
            await channel.close()

    @provide(scope=Scope.APP)
    def rest_link_repository(
        self, client: pb2_grpc.ScrapperServiceStub
    ) -> ILinkRepository:
        """Фабрика для создания экземпляра ILinkRepository.

        Returns
            ILinkRepository: экземпляр ILinkRepository.

        """
        return LinkRestRepository(client=client)

    @provide(scope=Scope.APP)
    def rest_chat_repository(
        self, client: pb2_grpc.ScrapperServiceStub
    ) -> IChatRepository:
        """Фабрика для создания экземпляра IChatRepository.

        Returns
            IChatRepository: экземпляр IChatRepository.

        """
        return ChatRestRepository(client=client)
