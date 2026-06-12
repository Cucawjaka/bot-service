import asyncio
import contextlib
from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

import structlog
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from dishka import AsyncContainer
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from prometheus_client import start_http_server
from prometheusrock import PrometheusMiddleware

from config import AppConfig, GRPCServerCongig, RestServerConfig
from infrastructure.bot.handlers.core_router import COMMANDS
from infrastructure.grpc_server.bootstrap import create_server
from infrastructure.kafka.notifications.dispatcher import KafkaNotificationDispatcher
from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor
from infrastructure.rest_server.api.notification_router import notification_router
from infrastructure.rest_server.exception_handlers import validation_exception_handler
from infrastructure.rest_server.middlewares.log import log_middleware
from infrastructure.runners.pushgateway_metrics import PushgatewayMetricsRunner

if TYPE_CHECKING:
    from threading import Thread
    from wsgiref.simple_server import WSGIServer

    from grpc.aio import Server

logger = structlog.get_logger(__name__)


def create_lifespan(  # noqa: C901, PLR0915
    container: AsyncContainer,
    dp: Dispatcher,
    pushgateway_metrics_runner: PushgatewayMetricsRunner,
    app_config: AppConfig,
    rest_server_config: RestServerConfig,
) -> Callable[[FastAPI], contextlib.AbstractAsyncContextManager[None]]:
    """Создает lifespan для FastAPI приложения.

    Args:
        container (AsyncContainer): IoC контейнер
        dp (Dispatcher): диспетчер aiogram
        pushgateway_metrics_runner (PushgatewayMetricsRunner): отправляет метрики
            в pushgateway
        app_config (AppConfig): кофигурация приложения
        rest_server_config (RestServerConfig): конфигурация веб сервера

    Returns:
        Callable[[FastAPI], contextlib.AbstractAsyncContextManager[None]]:
        настроенный lifespan для FastAPI приложения

    """

    @asynccontextmanager
    async def lifespan(  # noqa: C901, PLR0912, PLR0915
        app: FastAPI,  # noqa: ARG001
    ) -> AsyncGenerator[None, None]:
        polling_task: asyncio.Task[None] | None = None

        grpc_server: Server | None = None
        supervisor: NotifyRunnersSupervisor | None = None
        notification_dispatcher: KafkaNotificationDispatcher | None = None

        metrics_server: WSGIServer | None = None
        metrics_thread: Thread | None = None

        try:
            if app_config.monitoring_model == "PUSH":
                pushgateway_metrics_runner.start()
            elif app_config.monitoring_model == "PULL":
                metrics_server, metrics_thread = start_http_server(
                    port=rest_server_config.metrics_port,
                    addr=rest_server_config.rest_server_host,
                )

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
            if metrics_server is not None:
                try:
                    await asyncio.to_thread(metrics_server.shutdown)
                    metrics_server.server_close()

                    if metrics_thread is not None:
                        metrics_thread.join(timeout=5)
                except Exception:
                    logger.exception("Ошибка при остановки metrics server")

            if app_config.monitoring_model == "PUSH":
                try:
                    await pushgateway_metrics_runner.stop()
                except Exception:
                    logger.exception("Ошибка при остановке pushgateway_metrics_runner")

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
    dp: Dispatcher,
    container: AsyncContainer,
    pushgateway_metrics_runner: PushgatewayMetricsRunner,
    app_config: AppConfig,
    rest_server_config: RestServerConfig,
) -> FastAPI:
    """Создает FastAPI приложение с настроенным lifespan.

    Args:
        dp (Dispatcher): диспетчер aiogram
        container (AsyncContainer): IoC контейнер
        pushgateway_metrics_runner (PushgatewayMetricsRunner): отправляет метрики
            в pushgateway
        app_config (AppConfig): кофигурация приложения
        rest_server_config (RestServerConfig): конфигурация веб сервера

    Returns:
        FastAPI: FastAPI приложение

    """
    app = FastAPI(
        lifespan=create_lifespan(
            container,
            dp,
            pushgateway_metrics_runner=pushgateway_metrics_runner,
            app_config=app_config,
            rest_server_config=rest_server_config,
        ),
        docs_url="/docs",
        title="Bot Service API",
    )

    setup_dishka(container=container, app=app)

    app.middleware("http")(log_middleware)
    app.add_middleware(
        PrometheusMiddleware,
        app_name="bot-service",
        remove_labels=["headers"],
    )

    app.include_router(notification_router)

    app.exception_handler(RequestValidationError)(validation_exception_handler)

    return app
