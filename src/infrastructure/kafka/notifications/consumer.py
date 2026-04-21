import asyncio
from collections.abc import AsyncGenerator
from typing import Any

from confluent_kafka import KafkaException, TopicPartition
from confluent_kafka.aio import AIOConsumer

from errors.application import IntegrationError
from infrastructure.kafka.notifications.dto import KafkaMessageMetadataDTO
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor


class NotificationConsumer:
    """Класс для получения сообщений об уведомлениях из кафки."""

    def __init__(
        self,
        consumer: AIOConsumer,
        topic_name: str,
    ) -> None:
        self._consumer = consumer
        self._topic_name = topic_name

    async def start(self, supervisor: NotifyRunnersSupervisor) -> None:
        """Подписывает консьюмер на топик в кафке."""

        async def on_assign(
            consumer: AIOConsumer,  # noqa: ARG001
            partitions: list[TopicPartition],
        ) -> None:
            for tp in partitions:
                supervisor.assign_partition(tp.partition)

        async def on_revoke(
            consumer: AIOConsumer,  # noqa: ARG001
            partitions: list[TopicPartition],
        ) -> None:
            await asyncio.gather(
                *(supervisor.revoke_partition(tp.partition) for tp in partitions)
            )

        async def on_lost(
            consumer: AIOConsumer,  # noqa: ARG001
            partitions: list[TopicPartition],
        ) -> None:
            await asyncio.gather(
                *(supervisor.lost_partition(tp.partition) for tp in partitions)
            )

        await self._consumer.subscribe(
            [self._topic_name],
            on_assign=on_assign,
            on_revoke=on_revoke,
            on_lost=on_lost,
        )

    async def notification_events(
        self,
    ) -> AsyncGenerator[KafkaMessageMetadataDTO, None]:
        """Читает сообщения из топика с уведомлениями из кафки.

        Raises:
            IntegrationError: при ошибках интеграции с внешними сервисами

        Yields:
            tuple[KafkaMessageMetadataDTO, None]: dto c байтами сообщения
                и метаинформацией

        """
        while True:
            try:
                msg = await self._consumer.poll(timeout=1.0)
                if msg is None:
                    continue

                if msg.error():
                    msg = f"Ошибка сообщения из кафки: {msg.error()}"
                    raise IntegrationError(msg)

                yield KafkaMessageMetadataDTO(
                    value=msg.value(),
                    topic_name=msg.topic(),
                    partition=msg.partition(),
                    offset=msg.offset(),
                    key=msg.key(),
                    raw_message=msg,
                )

            except KafkaException as e:
                kafka_error = e.args[0]
                msg = (
                    "Ошибка при получении сообщения из кафки: "
                    f"{kafka_error.code()} - {kafka_error.str()}"
                )
                raise IntegrationError(msg) from e

    async def commit(self, msg: Any) -> None:  # noqa: ANN401
        """Помечает сообщение как обработанное в кафке."""
        await self._consumer.store_offsets(message=msg)
        await self._consumer.commit()
