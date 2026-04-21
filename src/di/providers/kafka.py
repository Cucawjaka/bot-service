from collections.abc import AsyncGenerator
from pathlib import Path

from confluent_kafka.aio import AIOConsumer, AIOProducer
from confluent_kafka.schema_registry import AsyncSchemaRegistryClient
from confluent_kafka.schema_registry.avro import (
    AsyncAvroDeserializer,
    AsyncAvroSerializer,
)
from dishka import Provider, Scope, provide

from application.services.validate_link import ValidateLinkServise
from config import KafkaConfig, SchemaRegistryConfig
from infrastructure.kafka.notifications.client import KafkaNotificationClient
from infrastructure.kafka.notifications.consumer import NotificationConsumer
from infrastructure.kafka.notifications.dispatcher import KafkaNotificationDispatcher
from infrastructure.kafka.notifications.dlq_producer import NotificationDLQProducer
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor

KAFKA_NOTIFICATION_DLQ_SCHEMA_PATH = (
    Path(__file__).resolve().parents[2]
    / "infrastructure"
    / "kafka"
    / "schemas"
    / "link_update_dlq.avsc"
)


class KafkaProvider(Provider):
    """Провайдер для разрешения зависимостей, связанных с кафкой."""

    @provide(scope=Scope.APP)
    def kafka_notification_dlq_schema(self) -> str:
        """Читает из файла avro схему."""
        return KAFKA_NOTIFICATION_DLQ_SCHEMA_PATH.read_text(encoding="utf-8")

    @provide(scope=Scope.APP)
    async def producer(self, config: KafkaConfig) -> AsyncGenerator[AIOProducer, None]:
        """Создает продьюсер для работы с топиком уведомлений в кафке."""
        producer = AIOProducer(producer_conf=config.producer_config)

        try:
            yield producer
        finally:
            await producer.close()

    @provide(scope=Scope.APP)
    async def consumer(self, config: KafkaConfig) -> AsyncGenerator[AIOConsumer, None]:
        """Создает консьюмер для работы с топиком уведомлений в кафке."""
        consumer = AIOConsumer(consumer_conf=config.consumer_config)

        try:
            yield consumer
        finally:
            await consumer.close()

    @provide(scope=Scope.APP)
    async def schema_registry_client(
        self, config: SchemaRegistryConfig
    ) -> AsyncGenerator[AsyncSchemaRegistryClient, None]:
        """Создает клиента для обращений к service registry."""
        async with AsyncSchemaRegistryClient(conf=config.client_config) as client:
            yield client

    @provide(scope=Scope.APP)
    async def serializer(
        self,
        schema_registry_client: AsyncSchemaRegistryClient,
        kafka_notification_dlq_schema: str,
    ) -> AsyncAvroSerializer:
        """Создает класс для сериализации сообщений в avro."""
        return await AsyncAvroSerializer(
            schema_registry_client=schema_registry_client,  # type: ignore  # noqa: PGH003
            schema_str=kafka_notification_dlq_schema,  # type: ignore  # noqa: PGH003
        )

    @provide(scope=Scope.APP)
    async def deserializer(
        self,
        schema_registry_client: AsyncSchemaRegistryClient,
    ) -> AsyncAvroDeserializer:
        """Создает класс для десериализации сообщений из avro."""
        return await AsyncAvroDeserializer(
            schema_registry_client=schema_registry_client,  # type: ignore  # noqa: PGH003
        )

    @provide(scope=Scope.APP)
    def notification_consumer(
        self, config: KafkaConfig, consumer: AIOConsumer
    ) -> NotificationConsumer:
        """Создает консьюмера для чтения топика с уведомлениями."""
        return NotificationConsumer(
            consumer=consumer, topic_name=config.kafka_notification_topic_name
        )

    @provide(scope=Scope.APP)
    def notification_dlq_producer(
        self,
        config: KafkaConfig,
        producer: AIOProducer,
        serializer: AsyncAvroSerializer,
    ) -> NotificationDLQProducer:
        """Создает продьюсер для записи в dlq топик с уведомлениями."""
        return NotificationDLQProducer(
            producer=producer,
            topic_name=config.kafka_notification_dlq_topic_name,
            serializer=serializer,
        )

    @provide(scope=Scope.APP)
    def client(
        self,
        consumer: NotificationConsumer,
        dlq_producer: NotificationDLQProducer,
        deserializer: AsyncAvroDeserializer,
        validate_link_service: ValidateLinkServise,
    ) -> KafkaNotificationClient:
        """Создает клиент для работы с кафкой."""
        return KafkaNotificationClient(
            consumer=consumer,
            dlq_producer=dlq_producer,
            deserializer=deserializer,
            validate_link_service=validate_link_service,
        )

    @provide(scope=Scope.APP)
    def notification_dispatcher(
        self,
        client: KafkaNotificationClient,
        notify_supervisor: NotifyRunnersSupervisor,
    ) -> KafkaNotificationDispatcher:
        """Создает диспетчера для роутинга сообщений из кафка на воркеров."""
        return KafkaNotificationDispatcher(
            client=client,
            supervisor=notify_supervisor,
        )
