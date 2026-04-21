import asyncio
import contextlib

import structlog

from infrastructure.kafka.notifications.client import KafkaNotificationClient
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor

logger = structlog.get_logger(__name__)


class KafkaNotificationDispatcher:
    """Класс для распределения сообщений из кафки по воркерам."""

    def __init__(
        self,
        client: KafkaNotificationClient,
        supervisor: NotifyRunnersSupervisor,
    ) -> None:
        self._task: asyncio.Task[None] | None = None
        self._client = client
        self._supervisor = supervisor

    async def start(self) -> None:
        """Запускает диспетчер как фоновую задачу, если он ещё не запущен."""
        if self._task is not None and not self._task.done():
            return

        await self._client.start(self._supervisor)

        self._task = asyncio.create_task(
            self._run(), name="kafka-notification-dispatcher"
        )

    async def stop(self) -> None:
        """Останавливает диспетчер и дожидается завершения фоновой задачи."""
        if self._task is None:
            return

        self._task.cancel()

        with contextlib.suppress(asyncio.CancelledError):
            await self._task

        self._task = None

    async def _run(self) -> None:
        """Запускает работу диспетчера."""
        async for event, partition_number in self._client.receive_event():
            queue = self._supervisor.get_queue(partition_number)
            if queue is None:
                logger.error(
                    f"Неизвестная партиция, partition_number = {partition_number}"
                )
                continue

            await queue.put(event)
