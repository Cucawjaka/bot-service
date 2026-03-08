import structlog
from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from infrastructure.enums.api_error_codes import ApiErrorCode
from infrastructure.schemas.schemas import ApiErrorResponse

logger = structlog.getLogger(__name__)


async def validation_exception_handler(
    request: Request,  # noqa: ARG001
    exc: RequestValidationError,
) -> JSONResponse:
    """Хэндлер для возврата ошибки при неккореткных параметрах запроса.

    Args:
        request (Request): экземпляр запроса, вызвавшего ошибку
        exc (RequestValidationError): экземпляр класса ошибки

    Returns:
        JSONResponse: json ответ

    """
    logger.exception("Некорректные параметры запроса", error=str(exc))

    error = ApiErrorResponse(
        description="Некорректные параметры запроса",
        code=ApiErrorCode.VALIDATION_ERROR,
        exception_name=exc.__class__.__name__,
        exception_message=str(exc.errors()),
        stacktrace=[],
    )

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error.model_dump(by_alias=True),
    )
