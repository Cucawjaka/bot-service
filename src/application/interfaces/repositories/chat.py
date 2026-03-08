from typing import Protocol

from application.dto.request_context import RequestContextDTO


class IChatRepository(Protocol):
    """Репозиторий для работы с чатами."""

    async def register(self, chat_id: int, context: RequestContextDTO) -> None:
        """Регистрирует чат.

        Args:
            context (RequestContextDTO): контекст запроса
            chat_id (int): идентификатор чата

        Returns:
            None

        Raises:
            ChatIsAlreadyRegisterError: при попытке зарегистрировать чат, который уже
                существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """

    async def delete(self, chat_id: int, context: RequestContextDTO) -> None:
        """Удаляет чат.

        Args:
            context (RequestContextDTO): контекст запроса
            chat_id (int): идентификатор чата

        Returns:
            None

        Raises:
            ChatDoesNotExistError: при попытке удалить чат, который не существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
