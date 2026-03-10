from typing import Any

import httpx
import pytest

from infrastructure.enums.api_error_codes import ApiErrorCode
from infrastructure.schemas.schemas import ApiErrorResponse


@pytest.mark.e2e
def test_valid_post_request(client: httpx.Client) -> None:
    """Тестирует успешный POST запрос."""
    response = client.post(
        "/updates",
        json={
            "id": "123",
            "url": "https://example.com",
            "description": "Example link",
            "tgChatIds": [1, 2],
        },
    )

    assert response.status_code == 200  # noqa: PLR2004


@pytest.mark.e2e
@pytest.mark.parametrize(
    "request_body",
    [
        {},
        {
            "id": 123,
            "url": "https://example.com",
            "description": "Example link",
            "tgChatIds": 1,
        },
    ],
)
def test_invalid_post_request(
    client: httpx.Client, request_body: dict[str, Any]
) -> None:
    """Тестирует POST запрос с неверными параметрами."""
    response = client.post(
        "/updates",
        json=request_body,
    )

    response_shema = ApiErrorResponse.model_validate(response.json())

    assert response_shema.description == "Некорректные параметры запроса"
    assert response_shema.code == ApiErrorCode.VALIDATION_ERROR
    assert response_shema.exception_name == "RequestValidationError"
    assert response_shema.stacktrace == []

    assert response.status_code == 400  # noqa: PLR2004
