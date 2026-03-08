import structlog

from application.dto.link import LinkDTO
from application.dto.request_context import RequestContextDTO
from application.interfaces.repositories.link import ILinkRepository

logger = structlog.getLogger(__name__)


class TrackLinkUseCase:
    """Use case для добавления ссылки в отслеживание."""

    def __init__(self, link_repository: ILinkRepository) -> None:
        self._link_repository = link_repository

    async def execute(self, link_dto: LinkDTO, context: RequestContextDTO) -> None:
        """Добавляет ссылку в отслеживание.

        Args:
            link_dto (LinkDTO): DTO с информацией о ссылке для отслеживания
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
        await self._link_repository.add(link_dto, context=context)
        logger.info(
            "Ссылка успешно отслеживается", link=link_dto.link, chat_id=link_dto.chat_id
        )
