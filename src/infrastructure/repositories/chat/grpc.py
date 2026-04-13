import grpc

import infrastructure.grpc.protos.scrapper_service.srcapper_service_pb2 as pb2
import infrastructure.grpc.protos.scrapper_service.srcapper_service_pb2_grpc as pb2_grpc
from application.dto.request_context import RequestContextDTO
from errors.application import (
    ChatDoesNotExistError,
    ChatIsAlreadyRegisterError,
    IntegrationError,
)
from logger_config import TRACE_HEADER_NAME


class ChatRestRepository:
    """Репозиторий для работы с чатами через протокол grpc."""

    def __init__(self, client: pb2_grpc.ScrapperServiceStub) -> None:
        self._client = client

    async def register(self, chat_id: int, context: RequestContextDTO) -> None:
        """Регистрирует чат.

        Args:
            chat_id (int): идентификатор чата
            context (RequestContextDTO): контекст запроса

        Returns:
            None

        Raises:
            ChatIsAlreadyRegisterError: при попытке зарегистрировать чат, который уже
                существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        try:
            await self._client.RegisterChat(
                pb2.ChatInfo(chat_id=chat_id),
                metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
            )

        except grpc.aio.AioRpcError as e:
            match e.code():
                case grpc.StatusCode.INVALID_ARGUMENT:
                    msg = "Некорректные параметры запроса к Scrapper service"
                    raise IntegrationError(msg) from None
                case grpc.StatusCode.ALREADY_EXISTS:
                    msg = f"Чат с id {chat_id} уже существует"
                    raise ChatIsAlreadyRegisterError(msg) from None
                case _:
                    msg = f"Ошибка при отправке запроса к Scrapper service: {e}"
                    raise IntegrationError(msg) from e
        else:
            return

    async def delete(self, chat_id: int, context: RequestContextDTO) -> None:
        """Удаляет чат.

        Args:
            chat_id (int): идентификатор чата
            context (RequestContextDTO): контекст запроса

        Returns:
            None

        Raises:
            ChatDoesNotExistError: при попытке удалить чат, который не существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        try:
            await self._client.DeleteChat(
                pb2.ChatInfo(chat_id=chat_id),
                metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
            )
        except grpc.aio.AioRpcError as e:
            match e.code():
                case grpc.StatusCode.INVALID_ARGUMENT:
                    msg = "Некорректные параметры запроса к Scrapper service"
                    raise IntegrationError(msg) from None
                case grpc.StatusCode.NOT_FOUND:
                    msg = f"Чат с id {chat_id} не найден"
                    raise ChatDoesNotExistError(msg) from None
                case _:
                    msg = f"Ошибка при отправке запроса к Scrapper service: {e}"
                    raise IntegrationError(msg) from e
        else:
            return
