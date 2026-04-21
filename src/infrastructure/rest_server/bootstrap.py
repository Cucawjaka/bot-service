import asyncio
import contextlib
from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager

import structlog
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from dishka import AsyncContainer
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from config import AppConfig, GRPCServerCongig
from infrastructure.bot.handlers.core_router import COMMANDS
from infrastructure.grpc_server.bootstrap import create_server
from infrastructure.kafka.notifications.dispatcher import KafkaNotificationDispatcher
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor
from infrastructure.rest_server.api.routers import notification_router
from infrastructure.rest_server.exception_handlers import validation_exception_handler
from infrastructure.rest_server.middlewares.log import log_middleware

logger = structlog.get_logger(__name__)


def create_lifespan(  # noqa: C901, PLR0915
    container: AsyncContainer, dp: Dispatcher, app_config: AppConfig
) -> Callable[[FastAPI], contextlib.AbstractAsyncContextManager[None]]:
    """Создает lifespan для FastAPI приложения.

    Args:
        container (AsyncContainer): IoC контейнер
        dp (Dispatcher): диспетчер aiogram
        app_config (AppConfig): кофигурация приложения

    Returns:
        Callable[[FastAPI], contextlib.AbstractAsyncContextManager[None]]:
        настроенный lifespan для FastAPI приложения

    """

    @asynccontextmanager
    async def lifespan(  # noqa: C901, PLR0912, PLR0915
        app: FastAPI,  # noqa: ARG001
    ) -> AsyncGenerator[None, None]:
        polling_task: asyncio.Task[None] | None = None

        grpc_server = None
        supervisor = None
        notification_dispatcher = None

        try:
            if not app_config.test_mode:
                bot: Bot = await container.get(Bot)

                await bot.delete_webhook(drop_pending_updates=True)
                await bot.set_my_commands(
                    [BotCommand(**command) for command in COMMANDS]
                )
                polling_task = asyncio.create_task(
                    dp.start_polling(
                        bot,
                        skip_updates=True,
                        handle_signals=False,
                        close_bot_session=False,
                    ),
                    name="telegram-polling",
                )

            if app_config.grpc_server_mode:
                grpc_config = await container.get(GRPCServerCongig)
                grpc_server = create_server(
                    container=container, grpc_endpoint=grpc_config.grpc_server_endpoint
                )

                await grpc_server.start()
                logger.info(
                    "gRPC сервер запущен", endpoint=grpc_config.grpc_server_endpoint
                )

            if app_config.kafka_consumer_mode:
                supervisor = await container.get(NotifyRunnersSupervisor)
                notification_dispatcher = await container.get(
                    KafkaNotificationDispatcher
                )

                supervisor.start(container=container)

                await notification_dispatcher.start()
                logger.info("Запущен консьюмер")

            yield
        finally:
            if app_config.kafka_consumer_mode:
                if notification_dispatcher is not None:
                    try:
                        await notification_dispatcher.stop()
                    except Exception:
                        logger.exception(
                            "Ошибка при остановке notification_dispatcherr"
                        )

                if supervisor is not None:
                    try:
                        await supervisor.stop()
                    except Exception:
                        logger.exception("Ошибка при остановке supervisor")

            if polling_task is not None:
                try:
                    await dp.stop_polling()
                except Exception:
                    logger.exception("Ошибка при остановке поллинга")

                polling_task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await polling_task

            if app_config.grpc_server_mode and grpc_server is not None:
                try:
                    await grpc_server.stop(None)
                    logger.info("gRPC сервер остановлен")
                except Exception:
                    logger.exception("Ошибка при остановке gRPC сервера")

            try:
                await container.close()
            except Exception:
                logger.exception("Ошибка при закрытии IoC контейнера")

    return lifespan


def create_app(
    dp: Dispatcher, container: AsyncContainer, app_config: AppConfig
) -> FastAPI:
    """Создает FastAPI приложение с настроенным lifespan.

    Args:
        dp (Dispatcher): диспетчер aiogram
        container (AsyncContainer): IoC контейнер
        app_config (AppConfig): кофигурация приложения

    Returns:
        FastAPI: FastAPI приложение

    """
    app = FastAPI(
        lifespan=create_lifespan(container, dp, app_config=app_config),
        docs_url="/docs",
        title="Bot Service API",
    )

    setup_dishka(container=container, app=app)

    app.middleware("http")(log_middleware)

    app.include_router(notification_router)

    app.exception_handler(RequestValidationError)(validation_exception_handler)

    return app
