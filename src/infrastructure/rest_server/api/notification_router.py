import structlog
from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter

from application.dto.link import LinkUpdatedDTO
from application.use_cases.send_notification import SendNotificationUseCase
from infrastructure.schemas.schemas import ApiErrorResponse, LinkUpdate

logger = structlog.getLogger(__name__)

notification_router: APIRouter = APIRouter(
    prefix="/updates", tags=["bot"], route_class=DishkaRoute
)


@notification_router.post(
    "",
    status_code=200,
    response_description="Обновление обработано",
    response_model=None,
    responses={
        400: {
            "model": ApiErrorResponse,
            "description": "Некорректные параметры запроса",
        }
    },
    summary="Отправить обновление",
)
async def link_update_processing(
    body: LinkUpdate,
    use_case: FromDishka[SendNotificationUseCase],
) -> None:
    """Эндпоинт для получения обновлений.

    Args:
        body (LinkUpdate): данные обновления ссылки.
        use_case (SendNotificationUseCase): use case для обработки обновления ссылки.

    """
    logger.info("Получено обновление по ссылке")

    dto: LinkUpdatedDTO = LinkUpdatedDTO(
        link_id=body.id,
        url=str(body.url),
        description=body.description,
        tg_chat_ids=body.tg_chat_ids,
    )
    await use_case.execute(dto)
