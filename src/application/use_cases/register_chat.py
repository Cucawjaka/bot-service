import structlog

from application.dto.request_context import RequestContextDTO
from application.interfaces.repositories.chat import IChatRepository
from errors.application import ChatIsAlreadyRegisterError

logger = structlog.getLogger(__name__)


class RegisterChatUseCase:
    """Use case для регистрации чата."""

    def __init__(self, chat_repository: IChatRepository) -> None:
        self._chat_repository = chat_repository

    async def execute(self, chat_id: int, context: RequestContextDTO) -> None:
        """Регистрирует чат с пользователем.

        Args:
            chat_id (int): id чата с пользователем.
            context (RequestContextDTO): контекст запроса.

        Returns:
            None

        Raises:
            ChatIsAlreadyRegisterError: при попытке зарегестрировать чат, который уже
                существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        try:
            await self._chat_repository.register(chat_id=chat_id, context=context)
            logger.info("Чат усппешно зарегестрирован", chat_id=chat_id)
        except ChatIsAlreadyRegisterError as e:
            logger.info("Чат уже зарегестрирован", error=str(e), chat_id=chat_id)
