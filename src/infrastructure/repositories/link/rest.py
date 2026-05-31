import httpx

from application.dto.link import LinkDTO, LinkToDeleteDTO
from application.dto.request_context import RequestContextDTO
from errors.application import (
    ChatDoesNotExistError,
    IntegrationError,
    LinkIsAlreadyTrackedError,
    LinkIsIncorrectError,
    LinkIsNotSupportedError,
    NotFoundError,
)
from infrastructure.enums.api_error_codes import ApiErrorCode
from infrastructure.metrics.metrics import observe_command_duration
from logger_config import TRACE_HEADER_NAME


class LinkRestRepository:
    """Репозиторий для работы с ссылками."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    @observe_command_duration(scope="scrapper_sync_api", scope_type="POST links")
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
        try:
            response = await self._client.post(
                "links",
                headers={
                    "Tg-Chat-Id": str(save_link_dto.chat_id),
                    TRACE_HEADER_NAME: context.trace_id,
                },
                json={
                    "link": save_link_dto.link,
                    "tags": save_link_dto.tags,
                    "filters": save_link_dto.filters,
                },
            )
        except httpx.RequestError as e:
            msg = f"Ошибка при отправке запроса к API Scrapper service: {e}"
            raise IntegrationError(msg) from e

        match response.status_code:
            case 200:
                return
            case 400:
                error_code: str = response.json().get("code", "")
                match error_code:
                    case ApiErrorCode.LINK_NOT_SUPPORTED.value:
                        msg = f"Ссылка {save_link_dto.link} не поддерживается"
                        raise LinkIsNotSupportedError(msg)
                    case ApiErrorCode.LINK_INCORRECT.value:
                        msg = f"Ссылка {save_link_dto.link} некорректна"
                        raise LinkIsIncorrectError(msg)
                    case ApiErrorCode.VALIDATION_ERROR.value:
                        msg = "Некорректные параметры запроса к API Scrapper service"
                        raise IntegrationError(msg)
                    case _:
                        msg = f"Непредвиденный код ошибки {error_code} от API Scrapper"
                        raise IntegrationError(msg)
            case 404:
                msg = f"Чат с id {save_link_dto.chat_id} не найден"
                raise ChatDoesNotExistError(msg)
            case 409:
                msg = f"Ссылка {save_link_dto.link} уже отслеживается для чата"
                raise LinkIsAlreadyTrackedError(msg)
            case _:
                msg = f"Непредвиденный статус код {response.status_code}"
                raise IntegrationError(msg)

    @observe_command_duration(scope="scrapper_sync_api", scope_type="DELETE links")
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
        try:
            response = await self._client.request(
                method="DELETE",
                url="links",
                headers={
                    "Tg-Chat-Id": str(link_to_delete_dto.chat_id),
                    TRACE_HEADER_NAME: context.trace_id,
                },
                json={"link": link_to_delete_dto.link},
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
                msg = f"Чат с id {link_to_delete_dto.chat_id} или ссылка не найдены"
                raise NotFoundError(msg)
            case _:
                msg = f"Непредвиденный статус код {response.status_code}"
                raise IntegrationError(msg)

    @observe_command_duration(scope="scrapper_sync_api", scope_type="GET links")
    async def get_all(self, chat_id: int, context: RequestContextDTO) -> list[LinkDTO]:
        """Возвращает список отслеживаемых ссылок.

        Args:
            context (RequestContextDTO): контекст запроса
            chat_id (int): идентификатор чата

        Returns:
            list[str]: список отслеживаемых ссылок

        Raises:
            ChatDoesNotExistError: при попытке получить список ссылок для чата, который
                не существует
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        try:
            response = await self._client.get(
                "links",
                headers={
                    "Tg-Chat-Id": str(chat_id),
                    TRACE_HEADER_NAME: context.trace_id,
                },
            )
        except httpx.RequestError as e:
            msg = f"Ошибка при отправке запроса к API Scrapper service: {e}"
            raise IntegrationError(msg) from e

        match response.status_code:
            case 200:
                return [
                    LinkDTO(
                        chat_id=chat_id,
                        link=link["link"],
                        tags=link["tags"],
                        filters=link["filters"],
                    )
                    for link in response.json()
                ]
            case 400:
                msg = "Некорректные параметры запроса к API Scrapper service"
                raise IntegrationError(msg)
            case 404:
                msg = f"Чат с id {chat_id} не найден"
                raise ChatDoesNotExistError(msg)
            case _:
                msg = f"Непредвиденный статус код {response.status_code}"
                raise IntegrationError(msg)
