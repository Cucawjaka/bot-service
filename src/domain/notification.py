from dataclasses import dataclass, field


@dataclass
class Notification:
    """Класс для представления уведомления."""

    chat_id: int
    url: str
    message: str = field(default="Пришло новое уведомление о ссылке")
