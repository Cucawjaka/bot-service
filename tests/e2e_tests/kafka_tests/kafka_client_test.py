import asyncio
from typing import TYPE_CHECKING

import pytest
from confluent_kafka.aio import AIOConsumer, AIOProducer
from confluent_kafka.schema_registry.avro import AsyncAvroSerializer
from confluent_kafka.serialization import MessageField, SerializationContext

from config import KafkaConfig
from infrastructure.kafka.notifications.client import KafkaNotificationClient

if TYPE_CHECKING:
    from application.dto.notification import NotifyEventPayload


@pytest.mark.kafka_test
@pytest.mark.asyncio
async def test_receive_valid_message(
    client: KafkaNotificationClient,
    producer: AIOProducer,
    serializer: AsyncAvroSerializer,
    kafka_config: KafkaConfig,
) -> None:
    """Проверяет получение и десериализацию валидного сообщения."""
    value_dict: NotifyEventPayload = {
        "event_id": 1,
        "id": "1",
        "url": "https://github.com",
        "description": "test",
        "tgChatIds": [1, 2],
        "trace_id": "12345678-9012-3456-7890-123456789012",
    }

    value_bytes = await serializer(
        value_dict,
        SerializationContext(
            kafka_config.kafka_notification_topic_name, MessageField.VALUE
        ),
    )

    future_result = await producer.produce(
        topic=kafka_config.kafka_notification_topic_name, value=value_bytes
    )
    await future_result

    generator = client.receive_event()
    try:
        message, _ = await asyncio.wait_for(anext(generator), timeout=5)
    finally:
        await generator.aclose()

    assert message.context.trace_id == "12345678-9012-3456-7890-123456789012"
    assert message.event.event_id == 1
    assert message.event.link_id == "1"
    assert message.event.description == "test"
    assert message.event.tg_chat_ids == [1, 2]

    await generator.aclose()


@pytest.mark.kafka_test
@pytest.mark.asyncio
async def test_validation_error_handling(
    client: KafkaNotificationClient,
    producer: AIOProducer,
    serializer: AsyncAvroSerializer,
    kafka_config: KafkaConfig,
    dlq_consumer: AIOConsumer,
) -> None:
    """Проверяет отправку невалидного сообщения в dlq."""
    value_dict: NotifyEventPayload = {
        "event_id": -1,
        "id": "1",
        "url": "",
        "description": "",
        "tgChatIds": [],
        "trace_id": "",
    }

    value_bytes = await serializer(
        value_dict,
        SerializationContext(
            kafka_config.kafka_notification_topic_name, MessageField.VALUE
        ),
    )

    future_result = await producer.produce(
        topic=kafka_config.kafka_notification_topic_name, value=value_bytes
    )
    await future_result

    generator = client.receive_event()

    try:
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(anext(generator), timeout=1)

        msg = await dlq_consumer.poll(1)
        assert msg is not None

    finally:
        await generator.aclose()


@pytest.mark.kafka_test
@pytest.mark.asyncio
async def test_serializer_error_handling(
    client: KafkaNotificationClient,
    producer: AIOProducer,
    kafka_config: KafkaConfig,
    dlq_consumer: AIOConsumer,
) -> None:
    """Проверяет отправку битого сообщения в dlq."""
    bad_value_bytes = b"not-avro-payload"

    future_result = await producer.produce(
        topic=kafka_config.kafka_notification_topic_name,
        value=bad_value_bytes,
    )
    await future_result

    generator = client.receive_event()

    try:
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(anext(generator), timeout=1)

        msg = await dlq_consumer.poll(1)
        assert msg is not None

    finally:
        await generator.aclose()
