from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class KafkaMessageMetadataDTO:
    """DTO с метаинформацией о сообщении из кафка."""

    raw_message: Any

    value: bytes | None
    topic_name: str
    partition: int
    offset: int

    key: bytes | None = None


@dataclass(frozen=True, slots=True)
class NotificationProcessingErrorDTO:
    """DTO с информацией об ошибке."""

    topic_name: str
    partition: int
    offset: int

    value: bytes | None

    error_name: str
    error_message: str

    failed_at: datetime

    event_id: int | None = None
    trace_id: str | None = None
    tg_chat_ids: list[int] | None = None

    key: bytes | None = None

    def to_dict(self) -> dict[str, Any]:
        """Преобразует DTO в словарь для сериализации."""
        return {
            "event_id": self.event_id,
            "trace_id": self.trace_id,
            "tg_chat_ids": self.tg_chat_ids,
            "topic_name": self.topic_name,
            "partition": self.partition,
            "offset": self.offset,
            "key": self.key,
            "value": self.value,
            "error_name": self.error_name,
            "error_message": self.error_message,
            "failed_at": self.failed_at.isoformat(),
        }
