import json

import pytest
from fastapi.exceptions import RequestValidationError
from pytest_mock import MockerFixture

from infrastructure.enums.api_error_codes import ApiErrorCode
from infrastructure.rest_server.exception_handlers import validation_exception_handler


@pytest.mark.asyncio
async def test_validation_exception_handler(mocker: MockerFixture) -> None:
    """Проверяет обработку RequestValidationError."""
    mocker.patch("infrastructure.rest_server.exception_handlers.logger")
    errors = [
        {
            "type": "missing",
            "loc": ("body", "url"),
            "msg": "Field required",
            "input": None,
        }
    ]
    exc = RequestValidationError(errors)
    request = mocker.Mock()

    result = await validation_exception_handler(request, exc)

    assert result.status_code == 400  # noqa: PLR2004
    body = json.loads(result.body)

    assert body == {
        "description": "Некорректные параметры запроса",
        "code": ApiErrorCode.VALIDATION_ERROR,
        "exceptionName": "RequestValidationError",
        "exceptionMessage": str(errors),
        "stacktrace": [],
    }
