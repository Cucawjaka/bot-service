import httpx

from application.dto.request_context import RequestContextDTO
from errors.application import (
    ChatDoesNotExistError,
    ChatIsAlreadyRegisterError,
    IntegrationError,
)
from infrastructure.metrics.metrics import observe_command_duration
from logger_config import TRACE_HEADER_NAME


class ChatRestRepository:
    """Репозиторий для работы с чатами через Scrapper service."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    @observe_command_duration(
        scope="scrapper_sync_api", scope_type="POST chats/{chat_id}"
    )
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
            response = await self._client.post(
                f"chats/{chat_id}",
                headers={
                    TRACE_HEADER_NAME: context.trace_id,
                },
            )
        except httpx.RequestError as e:
            msg = f"Ошибка при отправке запроса к API Scrapper service: {e}"
            raise IntegrationError(msg) from e

        match response.status_code:
            case 200:
                return
            case 400:
                msg = "Некорректные параметры запроса к API Scrapper service"
                raise IntegrationError(msg)
            case 409:
                msg = f"Чат с id {chat_id} уже существует"
                raise ChatIsAlreadyRegisterError(msg)
            case _:
                msg = f"Непредвиденный статус код {response.status_code}"
                raise IntegrationError(msg)

    @observe_command_duration(
        scope="scrapper_sync_api", scope_type="DELETE chats/{chat_id}"
    )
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
            response = await self._client.delete(
                f"chats/{chat_id}",
                headers={
                    TRACE_HEADER_NAME: context.trace_id,
                },
            )
        except httpx.RequestError as e:
            msg = f"Ошибка при отправке запроса к API Scrapper service: {e}"
            raise IntegrationError(msg) from e

        match response.status_code:
            case 200:
                return
            case 400:
                msg = "Некорректные параметры запроса к API Scrapper service"
                raise IntegrationError(msg)
            case 404:
                msg = f"Чат с id {chat_id} не найден"
                raise ChatDoesNotExistError(msg)
            case _:
                msg = f"Непредвиденный статус код {response.status_code}"
                raise IntegrationError(msg)
