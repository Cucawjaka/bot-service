import structlog

from application.dto.link import LinkToDeleteDTO
from application.dto.request_context import RequestContextDTO
from application.interfaces.repositories.link import ILinkRepository

logger = structlog.getLogger(__name__)


class UntrackLinkUseCase:
    """Use case для удаления ссылки из отслеживания."""

    def __init__(self, link_repository: ILinkRepository) -> None:
        self._link_repository = link_repository

    async def execute(
        self, link_delete_dto: LinkToDeleteDTO, context: RequestContextDTO
    ) -> None:
        """Выполняет use_case.

        Args:
            link_delete_dto (LinkToDeleteDTO): информация о ссылке для удаления
            context (RequestContextDTO): контекст запроса

        Raises:
            NotFoundError: при попытке удалить несуществующую ссылку или ссылку для
                чата, который не существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        await self._link_repository.delete(link_delete_dto, context=context)
        logger.info(
            "Пользователь успешно отписался от ссылки",
            link=link_delete_dto.link,
            chat_id=link_delete_dto.chat_id,
        )
