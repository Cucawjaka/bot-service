from typing import TYPE_CHECKING

import structlog
import uvicorn

from config import AppConfig, MetricsConfig, RestServerConfig
from di.container import create_container
from di.providers.aiogram_noop import NoopAiogramProvider
from di.providers.grpc_repositories import GRPCRepositoriesProvider
from infrastructure.bot.bootstrap import create_dispatcher
from infrastructure.rest_server.bootstrap import create_app
from infrastructure.runners.pushgateway_metrics import PushgatewayMetricsRunner
from logger_config import configure_logging

if TYPE_CHECKING:
    from aiogram import Dispatcher
    from fastapi import FastAPI


logger = structlog.getLogger(__name__)


def main() -> None:
    """Точка запуска приложения."""
    configure_logging()

    try:
        app_config = AppConfig()
        rest_server_config = RestServerConfig()
        metrics_config = MetricsConfig()
    except Exception as e:
        logger.exception("Ошибка при загрузке конфигурации", error=str(e))
        return

    container = create_container(
        bot_repositories_provider=(
            GRPCRepositoriesProvider() if app_config.grpc_client_mode else None
        ),
        aiogram_provider=NoopAiogramProvider() if app_config.test_mode else None,
    )

    dp: Dispatcher = create_dispatcher(container)

    pushgateway_metrics_runner = PushgatewayMetricsRunner(metrics_config=metrics_config)

    app: FastAPI = create_app(
        dp,
        container,
        pushgateway_metrics_runner=pushgateway_metrics_runner,
        app_config=app_config,
        rest_server_config=rest_server_config,
    )

    uvicorn.run(
        app=app,
        host=rest_server_config.rest_server_host,
        port=rest_server_config.rest_server_port,
    )


if __name__ == "__main__":
    logger.info("Start server")
    main()
