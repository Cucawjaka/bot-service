from typing import Protocol

from application.dto.link import LinkDTO, LinkToDeleteDTO
from application.dto.request_context import RequestContextDTO


class ILinkRepository(Protocol):
    """Репозиторий для работы со ссылками."""

    async def add(self, save_link_dto: LinkDTO, context: RequestContextDTO) -> None:
        """Добавляет ссылку для отслеживания.

        Args:
            save_link_dto (SaveLinkDTO): данные о ссылке для отслеживания
            context (RequestContextDTO): контекст запроса

        Raises:
            ChatDoesNotExistError: при попытке добавить ссылку для чата, который не
                существует
            LinkIsAlreadyTrackedError: при попытке добавить ссылку, которая уже
                отслеживается для чата
            IntegrationError: при ошибках интеграции с внешними сервисами
            LinkIsNotSupportedError: при попытке отслеживания неподдерживаемой ссылки
            LinkIsIncorrectError: при попытке отслеживания некорректной ссылки

        """

    async def delete(
        self, link_to_delete_dto: LinkToDeleteDTO, context: RequestContextDTO
    ) -> None:
        """Удаляет ссылку из отслеживания.

        Args:
            link_to_delete_dto (LinkToDeleteDTO): данные о ссылке для удаления
            context (RequestContextDTO): контекст запроса

        Raises:
            NotFoundError: при попытке удалить несуществующую ссылку или ссылку для
                чата, который не существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """

    async def get_all(self, chat_id: int, context: RequestContextDTO) -> list[LinkDTO]:
        """Возвращает список отслеживаемых ссылок.

        Args:
            chat_id (int): идентификатор чата
            context (RequestContextDTO): контекст запроса

        Returns:
            list[str]: список отслеживаемых ссылок

        Raises:
            NotFoundError: при попытке получить список ссылок для чата, который не
                существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        ...
