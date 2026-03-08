import dataclasses


@dataclasses.dataclass(frozen=True, slots=True)
class GetLinksDTO:
    """DTO для получения списка ссылок."""

    chat_id: int
    tags: list[str]


@dataclasses.dataclass(frozen=True, slots=True)
class LinkDTO:
    """DTO для регистрации ссылки."""

    chat_id: int
    link: str
    tags: list[str]
    filters: list[str]


@dataclasses.dataclass(frozen=True, slots=True)
class LinkToDeleteDTO:
    """DTO для удаления ссылки."""

    chat_id: int
    link: str


@dataclasses.dataclass(frozen=True, slots=True)
class LinkUpdatedDTO:
    """DTO для хранения информации об обновленной ссылке."""

    link_id: str
    url: str
    description: str
    tg_chat_ids: list[int]
