import grpc
import structlog
from dishka.integrations.grpcio import FromDishka, inject
from google.protobuf.empty_pb2 import Empty
from grpc.aio import ServicerContext
from pydantic import HttpUrl, TypeAdapter, ValidationError

import infrastructure.grpc.protos.bot_service.bot_service_pb2 as pb2
import infrastructure.grpc.protos.bot_service.bot_service_pb2_grpc as pb2_grpc
from application.dto.link import LinkUpdatedDTO
from application.use_cases.send_notification import SendNotificationUseCase
from infrastructure.enums.api_error_codes import ApiErrorCode
from infrastructure.schemas.schemas import ApiErrorResponse

logger = structlog.getLogger(__name__)

url_adapter = TypeAdapter(HttpUrl)


class BotServiceServicer(pb2_grpc.BotServiceServicer):
    """Реализация grpc сервера."""

    @inject
    async def ProcessUpdate(  # noqa: N802
        self,
        request: pb2.LinkUpdate,
        context: ServicerContext,
        use_case: FromDishka[SendNotificationUseCase],
    ) -> Empty:
        """Обрабатывает обновление ссылки."""
        return await self._process_update(
            request=request,
            context=context,
            use_case=use_case,
        )

    async def _process_update(
        self,
        request: pb2.LinkUpdate,
        context: grpc.aio.ServicerContext,
        use_case: SendNotificationUseCase,
    ) -> Empty:
        logger.info("Получено обновление по ссылке")

        try:
            url_adapter.validate_python(request.url)
            dto = LinkUpdatedDTO(
                link_id=request.id,
                url=request.url,
                description=request.description,
                tg_chat_ids=list(request.tg_chat_ids),
            )

            await use_case.execute(dto)

            return Empty()
        except ValidationError as exc:
            logger.exception("Некорректные параметры запроса", error=str(exc))

            error = ApiErrorResponse(
                description="Некорректные параметры запроса",
                code=ApiErrorCode.VALIDATION_ERROR,
                exception_name=exc.__class__.__name__,
                exception_message=str(exc.errors()),
                stacktrace=[],
            )

            await context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                details=error.model_dump_json(),
            )
        except Exception as exc:
            logger.exception("Внутренняя ошибка grpc", error=str(exc))
            await context.abort(grpc.StatusCode.INTERNAL, "internal server error")
