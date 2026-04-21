import asyncio
import contextlib
import dataclasses

import structlog
from dishka import AsyncContainer

from application.dto.link import LinkUpdatedDTO
from application.dto.notification import ReceivedNotificationMessage
from application.interfaces.repositories.notification_inbox import (
    INotificationInboxRepository,
)
from application.use_cases.send_notification import SendNotificationUseCase
from errors.application import NotificationSendFailedError

logger = structlog.get_logger(__name__)


class NotifyRunner:
    """Фоновый процесс, который отправляет сообщения об обновлениях в телеграм."""

    def __init__(
        self,
        *,
        queue: asyncio.Queue[ReceivedNotificationMessage | None],
        processing_retries: int,
        retry_delay_seconds: int,
        inbox_repository: INotificationInboxRepository,
    ) -> None:
        self._task: asyncio.Task[None] | None = None
        self._stop_event = asyncio.Event()

        self._revoked = False
        self._idle_event = asyncio.Event()
        self._idle_event.set()

        self._queue = queue
        self._retries = processing_retries
        self._retry_delay_seconds = retry_delay_seconds
        self._inbox_repository = inbox_repository

    def start(self, container: AsyncContainer) -> None:
        """Запускает фоновую задачу, если она ещё не запущена."""
        if self._task is not None and not self._task.done():
            return

        self._stop_event.clear()

        self._revoked = False
        self._idle_event.set()

        self._task = asyncio.create_task(self._run(container), name="notify-runner")

    async def stop(self) -> None:
        """Останавливает отправку сообщений."""
        if self._task is None:
            return

        self._stop_event.set()
        self._task.cancel()

        with contextlib.suppress(asyncio.CancelledError):
            await self._task

        self._task = None

    async def revoke(self, timeout_seconds: float = 5.0) -> None:
        """Мягкая остановка при отзыве partition."""
        if self._task is None:
            return

        self._revoked = True

        await self._queue.put(None)

        try:
            await asyncio.wait_for(self._idle_event.wait(), timeout=timeout_seconds)
        except TimeoutError:
            logger.warning("Воркер не успел завершить текущее сообщение")
            self._task.cancel()

        with contextlib.suppress(asyncio.CancelledError):
            await self._task

        self._drop_pending_items()
        self._task = None

    def _drop_pending_items(self) -> None:
        while True:
            try:
                self._queue.get_nowait()
            except asyncio.QueueEmpty:
                break
            else:
                self._queue.task_done()

    async def _ack_message(
        self, notification_message: ReceivedNotificationMessage
    ) -> None:
        await self._inbox_repository.mark_processed(
            event_id=notification_message.event.event_id,
            status="DELIVERED",
        )
        await notification_message.ack()

    async def _reject_message(
        self,
        notification_message: ReceivedNotificationMessage,
        error: Exception,
        tg_chat_ids: list[int] | None = None,
    ) -> None:
        await notification_message.reject(error, tg_chat_ids)

        await self._inbox_repository.mark_processed(
            event_id=notification_message.event.event_id,
            status="DLQ",
        )

    async def _process_notification_message(
        self,
        notification_message: ReceivedNotificationMessage,
        container: AsyncContainer,
    ) -> None:
        current_link_update = notification_message.event

        last_error: Exception | None = None
        failed_chat_ids: list[int] | None = list(current_link_update.tg_chat_ids)

        for retry in range(self._retries):
            try:
                if await self._inbox_repository.is_processed(
                    notification_message.event.event_id
                ):
                    await notification_message.ack()
                    return

                async with container() as request_container:
                    use_case = await request_container.get(SendNotificationUseCase)
                    result = await use_case.execute(
                        link_update=LinkUpdatedDTO(
                            link_id=current_link_update.link_id,
                            url=current_link_update.url,
                            description=current_link_update.description,
                            tg_chat_ids=current_link_update.tg_chat_ids,
                        )
                    )

                if not result.errors:
                    await self._ack_message(notification_message)
                    break

                failed_chat_ids = list(result.errors.keys())
                last_error = NotificationSendFailedError(
                    f"Не удалось отправить уведомления в чаты: {failed_chat_ids}"
                )
                current_link_update = dataclasses.replace(
                    current_link_update,
                    tg_chat_ids=list(result.errors.keys()),
                )
            except Exception as e:  # noqa: BLE001
                last_error = e

            if retry < self._retries - 1:
                await asyncio.sleep(min(self._retry_delay_seconds * (2**retry), 10))
        else:
            if last_error is None:
                last_error = NotificationSendFailedError(
                    "Не удалось полностью обработать сообщение"
                )

            await self._reject_message(
                notification_message=notification_message,
                error=last_error,
                tg_chat_ids=failed_chat_ids,
            )

    async def _run(self, container: AsyncContainer) -> None:
        while not self._stop_event.is_set():
            if self._revoked:
                break

            notification_message = await self._queue.get()
            if notification_message is None:
                self._queue.task_done()
                if self._revoked:
                    break
                continue

            self._idle_event.clear()
            try:
                await self._process_notification_message(
                    notification_message=notification_message, container=container
                )
            except Exception as e:
                logger.exception(
                    "Ошибка в процессе отправки уведомлений",
                    error=str(e),
                    trace_id=notification_message.context.trace_id,
                )
            finally:
                self._idle_event.set()
                self._queue.task_done()
