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

from config import GRPCServerCongig
from infrastructure.bot.handlers.core_router import COMMANDS
from infrastructure.grpc_server.bootstrap import create_server
from infrastructure.rest_server.api.routers import notification_router
from infrastructure.rest_server.exception_handlers import validation_exception_handler
from infrastructure.rest_server.middlewares.log import log_middleware

logger = structlog.get_logger(__name__)


def create_lifespan(
    container: AsyncContainer,
    dp: Dispatcher,
    *,
    test_mode: bool = False,
    grpc_mode: bool = False,
) -> Callable[[FastAPI], contextlib.AbstractAsyncContextManager[None]]:
    """Создает lifespan для FastAPI приложения.

    Args:
        container (AsyncContainer): IoC контейнер
        dp (Dispatcher): диспетчер aiogram
        test_mode (bool): флаг тестового режима
        grpc_mode (bool): флаг gRPC режима

    Returns:
        Callable[[FastAPI], contextlib.AbstractAsyncContextManager[None]]:
        настроенный lifespan для FastAPI приложения

    """

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:  # noqa: ARG001
        polling_task: asyncio.Task[None] | None = None
        if not test_mode:
            bot: Bot = await container.get(Bot)

            await bot.delete_webhook(drop_pending_updates=True)
            await bot.set_my_commands([BotCommand(**command) for command in COMMANDS])
            polling_task = asyncio.create_task(
                dp.start_polling(
                    bot,
                    skip_updates=True,
                    handle_signals=False,
                    close_bot_session=False,
                )
            )

        if grpc_mode:
            grpc_config = await container.get(GRPCServerCongig)
            grpc_server = create_server(
                container=container, grpc_endpoint=grpc_config.grpc_server_endpoint
            )

            await grpc_server.start()
            logger.info(
                "gRPC сервер запущен", endpoint=grpc_config.grpc_server_endpoint
            )

        try:
            yield
        finally:
            if polling_task is not None:
                await dp.stop_polling()
                polling_task.cancel()

                with contextlib.suppress(asyncio.CancelledError):
                    await polling_task

            if grpc_mode:
                await grpc_server.stop(None)
                logger.info("gRPC сервер остановлен")

            await container.close()

    return lifespan


def create_app(
    dp: Dispatcher,
    container: AsyncContainer,
    *,
    test_mode: bool = False,
    grpc_mode: bool = False,
) -> FastAPI:
    """Создает FastAPI приложение с настроенным lifespan.

    Args:
        dp (Dispatcher): диспетчер aiogram
        container (AsyncContainer): IoC контейнер
        test_mode (bool): флаг тестового режима
        grpc_mode (bool): флаг gRPC режима

    Returns:
        FastAPI: FastAPI приложение

    """
    app = FastAPI(
        lifespan=create_lifespan(
            container, dp, test_mode=test_mode, grpc_mode=grpc_mode
        ),
        docs_url="/docs",
        title="Bot Service API",
    )

    setup_dishka(container=container, app=app)

    app.middleware("http")(log_middleware)

    app.include_router(notification_router)

    app.exception_handler(RequestValidationError)(validation_exception_handler)

    return app
