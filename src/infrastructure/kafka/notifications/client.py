from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from typing import Any, cast

from confluent_kafka.avro.serializer import SerializerError
from confluent_kafka.schema_registry.avro import AsyncAvroDeserializer
from confluent_kafka.serialization import (
    MessageField,
    SerializationContext,
    SerializationError,
)

from application.dto.notification import (
    NotifyEventDTO,
    NotifyEventPayload,
    ReceivedNotificationMessage,
)
from application.dto.request_context import RequestContextDTO
from application.services.validate_link import ValidateLinkServise
from infrastructure.kafka.notifications.consumer import NotificationConsumer
from infrastructure.kafka.notifications.dlq_producer import NotificationDLQProducer
from infrastructure.kafka.notifications.dto import NotificationProcessingErrorDTO
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor


class KafkaNotificationClient:
    """Клиент для работы с кафкой."""

    def __init__(
        self,
        consumer: NotificationConsumer,
        dlq_producer: NotificationDLQProducer,
        deserializer: AsyncAvroDeserializer,
        validate_link_service: ValidateLinkServise,
    ) -> None:
        self._consumer = consumer
        self._dlq_producer = dlq_producer
        self._deserializer = deserializer
        self._validate_link_service = validate_link_service

    async def start(self, supervisor: NotifyRunnersSupervisor) -> None:
        """Подписывает консьюмер на топик в кафке."""
        await self._consumer.start(supervisor=supervisor)

    def _validate_message(
        self, value_dict: NotifyEventPayload | None
    ) -> NotifyEventPayload:
        if value_dict is None:
            msg = "Пустое сообщение"
            raise ValueError(msg)

        if value_dict["event_id"] <= 0:
            msg = f'event_id = {value_dict["event_id"]}, не может быть меньше 0'
            raise ValueError(msg)

        if not self._validate_link_service.is_valid(value_dict["url"]):
            msg = f'Ссылка url = {value_dict["url"]} некорректна'
            raise ValueError(msg)

        if not value_dict["description"].strip():
            msg = "Описание не может быть пустым."
            raise ValueError(msg)

        if not value_dict["id"].strip():
            msg = "ID ссылки не может быть пустым."
            raise ValueError(msg)

        if not value_dict["tgChatIds"]:
            msg = "Список чатов не может быть пустым."
            raise ValueError(msg)

        return value_dict

    async def receive_event(
        self,
    ) -> AsyncGenerator[tuple[ReceivedNotificationMessage, int], None]:
        """Сереализирует и валидирует сообщения из кафка.

        Yields:
            ReceivedNotificationMessage: DTO с информацией об обновлении
                и контексте запроса.

        """
        async for msg in self._consumer.notification_events():
            try:
                value_dict = cast(
                    NotifyEventPayload | None,
                    await self._deserializer(
                        msg.value,
                        SerializationContext(msg.topic_name, MessageField.VALUE),
                    ),
                )
            except (SerializerError, SerializationError) as e:
                error_dto = NotificationProcessingErrorDTO(
                    topic_name=msg.topic_name,
                    partition=msg.partition,
                    offset=msg.offset,
                    value=msg.value,
                    key=msg.key,
                    error_name=type(e).__name__,
                    error_message=str(e),
                    failed_at=datetime.now(tz=UTC),
                )
                await self._dlq_producer.send_message(error_dto)
                await self._consumer.commit(msg=msg.raw_message)
                continue

            async def _ack(msg: Any = msg.raw_message) -> None:  # noqa: ANN401
                await self._consumer.commit(msg=msg)

            async def _reject(
                e: Exception,
                tg_chat_ids: list[int] | None = None,
                msg: Any = msg,  # noqa: ANN401
                value_dict: NotifyEventPayload | None = value_dict,
            ) -> None:
                if tg_chat_ids is None:
                    tg_chat_ids = (
                        value_dict["tgChatIds"] if value_dict is not None else None
                    )
                error_dto = NotificationProcessingErrorDTO(
                    topic_name=msg.topic_name,
                    partition=msg.partition,
                    offset=msg.offset,
                    value=msg.value,
                    key=msg.key,
                    error_name=type(e).__name__,
                    error_message=str(e),
                    failed_at=datetime.now(tz=UTC),
                    event_id=value_dict["event_id"] if value_dict is not None else None,
                    trace_id=value_dict["trace_id"] if value_dict is not None else None,
                    tg_chat_ids=tg_chat_ids,
                )
                await self._dlq_producer.send_message(error_dto)
                await self._consumer.commit(msg=msg.raw_message)

            try:
                value_dict = self._validate_message(value_dict=value_dict)
            except ValueError as e:
                await _reject(e)
                continue

            yield (
                ReceivedNotificationMessage(
                    event=NotifyEventDTO(
                        event_id=value_dict["event_id"],
                        link_id=value_dict["id"],
                        url=value_dict["url"],
                        tg_chat_ids=value_dict["tgChatIds"],
                        description=value_dict["description"],
                    ),
                    context=RequestContextDTO(trace_id=value_dict["trace_id"]),
                    _ack_callback=_ack,
                    _reject_callback=_reject,
                ),
                msg.partition,
            )
