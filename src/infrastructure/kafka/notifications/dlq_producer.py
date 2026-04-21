from confluent_kafka import KafkaException
from confluent_kafka.aio import AIOProducer
from confluent_kafka.schema_registry import SchemaRegistryError
from confluent_kafka.schema_registry.avro import AsyncAvroSerializer
from confluent_kafka.serialization import MessageField, SerializationContext

from errors.application import IntegrationError
from infrastructure.kafka.notifications.dto import NotificationProcessingErrorDTO


class NotificationDLQProducer:
    """Продюсер для работы с dlq уведомлений."""

    def __init__(
        self, serializer: AsyncAvroSerializer, producer: AIOProducer, topic_name: str
    ) -> None:
        self._serializer = serializer
        self._producer = producer
        self._topic_name = topic_name

    async def send_message(self, error_dto: NotificationProcessingErrorDTO) -> None:
        """Отправляет информацию об ошибке в кафку.

        Args:
            error_dto (NotificationProcessingErrorDTO): DTO с информацией об ошибке

        Raises:
            IntegrationError: при ошибках интеграции с внешними сервисами

        """
        try:
            value_dict = error_dto.to_dict()
            try:
                value_bytes = await self._serializer(
                    value_dict,
                    SerializationContext(self._topic_name, MessageField.VALUE),
                )
            except (TypeError, ValueError) as e:
                msg = f"Ошибка сериализации, event_id = {error_dto.event_id}"
                raise IntegrationError(msg) from e
            except SchemaRegistryError as e:
                msg = (
                    "Ошибка работы с Schema Registry, "
                    f"event_id = {error_dto.event_id}"
                )
                raise IntegrationError(msg) from e

            if value_bytes is None:
                msg = "В результате сериализации получен None"
                raise IntegrationError(msg)

            future_result = await self._producer.produce(
                topic=self._topic_name, value=value_bytes
            )
            await future_result
        except KafkaException as e:
            kafka_error = e.args[0]
            msg = (
                "Ошибка при отправке сообщения в кафку: "
                f"{kafka_error.code()} - {kafka_error.str()}"
            )
            raise IntegrationError(msg) from e
