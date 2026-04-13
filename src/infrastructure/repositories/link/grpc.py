import grpc

import infrastructure.grpc.protos.scrapper_service.srcapper_service_pb2 as pb2
import infrastructure.grpc.protos.scrapper_service.srcapper_service_pb2_grpc as pb2_grpc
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
from infrastructure.schemas.schemas import ApiErrorResponse
from logger_config import TRACE_HEADER_NAME


class LinkRestRepository:
    """Репозиторий для работы с ссылками через протокол grpc."""

    def __init__(self, client: pb2_grpc.ScrapperServiceStub) -> None:
        self._client = client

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
            await self._client.TrackLink(
                pb2.AddLinkRequest(
                    link=save_link_dto.link,
                    tags=save_link_dto.tags,
                    filters=save_link_dto.filters,
                    chat_id=save_link_dto.chat_id,
                ),
                metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
            )

        except grpc.aio.AioRpcError as e:
            match e.code():
                case grpc.StatusCode.INVALID_ARGUMENT:
                    details = e.details()
                    if not details:
                        msg = "Непредвиденная ошибка от Scrapper"
                        raise IntegrationError(msg) from None
                    error = ApiErrorResponse.model_validate_json(details)

                    match error.code:
                        case ApiErrorCode.LINK_NOT_SUPPORTED.value:
                            msg = f"Ссылка {save_link_dto.link} не поддерживается"
                            raise LinkIsNotSupportedError(msg) from None
                        case ApiErrorCode.LINK_INCORRECT.value:
                            msg = f"Ссылка {save_link_dto.link} некорректна"
                            raise LinkIsIncorrectError(msg) from None
                        case ApiErrorCode.VALIDATION_ERROR.value:
                            msg = "Некорректные параметры запроса к Scrapper service"
                            raise IntegrationError(msg) from None
                        case _:
                            msg = f"Непредвиденный код ошибки {error.code} от Scrapper"
                            raise IntegrationError(msg) from None

                case grpc.StatusCode.NOT_FOUND:
                    msg = f"Чат с id {save_link_dto.chat_id} не найден"
                    raise ChatDoesNotExistError(msg) from None
                case grpc.StatusCode.ALREADY_EXISTS:
                    msg = f"Ссылка {save_link_dto.link} уже отслеживается для чата"
                    raise LinkIsAlreadyTrackedError(msg) from None
                case _:
                    msg = f"Ошибка при отправке запроса к Scrapper service: {e}"
                    raise IntegrationError(msg) from e
        else:
            return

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
            await self._client.UntrackLink(
                pb2.RemoveLinkRequest(
                    link=link_to_delete_dto.link, chat_id=link_to_delete_dto.chat_id
                ),
                metadata=((TRACE_HEADER_NAME.lower(), context.trace_id),),
            )
        except grpc.aio.AioRpcError as e:
            match e.code():
                case grpc.StatusCode.INVALID_ARGUMENT:
                    msg = "Некорректные параметры запроса к Scrapper service"
                    raise IntegrationError(msg) from None
                case grpc.StatusCode.NOT_FOUND:
                    msg = f"Чат с id {link_to_delete_dto.chat_id} или ссылка не найдены"
                    raise NotFoundError(msg) from None
                case _:
                    msg = f"Ошибка при отправке запроса к Scrapper service: {e}"
                    raise IntegrationError(msg) from e
        else:
            return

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
            response = await self._client.GetTrackedLinks(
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
            return [
                LinkDTO(
                    chat_id=chat_id,
                    link=link.url,
                    tags=list(link.tags),
                    filters=list(link.filters),
                )
                for link in response.links
            ]
