from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ApiErrorResponse(BaseModel):
    """Модель для описания структуры ответа при возникновении ошибки в API."""

    model_config = ConfigDict(populate_by_name=True)

    description: str
    code: str
    exception_name: str = Field(
        serialization_alias="exceptionName", validation_alias="exceptionName"
    )
    exception_message: str = Field(
        serialization_alias="exceptionMessage", validation_alias="exceptionMessage"
    )
    stacktrace: list[str]


class LinkUpdate(BaseModel):
    """Модель для описания тела запроса при обновлении ссылки."""

    id: str
    url: HttpUrl
    description: str
    tg_chat_ids: list[int] = Field(alias="tgChatIds")
