import asyncio
from asyncio import Queue

import structlog
from dishka import AsyncContainer

from application.dto.notification import ReceivedNotificationMessage
from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)
from infrastructure.runners.notify import NotifyRunner

logger = structlog.get_logger(__name__)


class NotifyRunnersSupervisor:
    """Управляет очередями и воркерами по partition."""

    def __init__(
        self,
        processing_retries: int,
        inbox_repository: INotificationInboxRepository,
        retry_delay_seconds: int = 1,
    ) -> None:
        self._processing_retries = processing_retries
        self._retry_delay_seconds = retry_delay_seconds
        self._inbox_repository = inbox_repository

        self._queues: dict[int, Queue[ReceivedNotificationMessage | None]] = {}
        self._runners: dict[int, NotifyRunner] = {}
        self._container: AsyncContainer | None = None

    @property
    def queues(self) -> dict[int, Queue[ReceivedNotificationMessage | None]]:
        """Очереди воркеров по partition."""
        return self._queues

    def start(self, container: AsyncContainer) -> None:
        """Сохраняет контейнер для последующего запуска воркеров."""
        self._container = container

    async def stop(self) -> None:
        """Останавливает всех воркеров и очищает внутренние структуры."""
        for runner in self._runners.values():
            await runner.stop()

        self._runners.clear()
        self._queues.clear()
        self._container = None

    def assign_partition(self, partition: int) -> None:
        """Создает очередь и воркера для партиции."""
        if partition in self._queues:
            return

        if self._container is None:
            logger.error("IoC контейнер не установлен")
            return

        queue: Queue[ReceivedNotificationMessage | None] = asyncio.Queue()
        runner = NotifyRunner(
            queue=queue,
            processing_retries=self._processing_retries,
            retry_delay_seconds=self._retry_delay_seconds,
            inbox_repository=self._inbox_repository,
        )

        runner.start(self._container)

        self._queues[partition] = queue
        self._runners[partition] = runner

    async def revoke_partition(self, partition: int) -> None:
        """Корректно останавливает воркер для партиции и удаляет его очередь."""
        runner = self._runners.pop(partition, None)
        self._queues.pop(partition, None)

        if runner is not None:
            await runner.revoke()

    async def lost_partition(self, partition: int) -> None:
        """Останавливает воркер для партиции и удаляет его очередь."""
        runner = self._runners.pop(partition, None)
        self._queues.pop(partition, None)

        if runner is not None:
            await runner.stop()

    def get_queue(
        self, partition: int
    ) -> Queue[ReceivedNotificationMessage | None] | None:
        """Возвращает очередь для partition, если она существует."""
        return self._queues.get(partition)
