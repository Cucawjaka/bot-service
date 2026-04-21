import structlog
from dishka import Provider, Scope, provide

from config import (
    GRPCServerCongig,
    HTTPClientsConfig,
    KafkaConfig,
    RedisConfig,
    RestServerConfig,
    SchemaRegistryConfig,
    TelegramConfig,
)

logger = structlog.getLogger(__name__)


class ConfigProvider(Provider):
    """Провайдер для разрешения зависимостей, связанных с конфигами."""

    @provide(scope=Scope.APP)
    def telegram_config(self) -> TelegramConfig:
        """Создает и возвращает экземпляр конфигурации Telegram.

        Returns
            TelegramConfig: объект с настройками Telegram.

        """
        try:
            config = TelegramConfig()
        except Exception as e:
            logger.exception("Ошибка при загрузке конфигурации", error=str(e))
            raise
        return config

    @provide(scope=Scope.APP)
    def rest_server_config(self) -> RestServerConfig:
        """Создает и возвращает экземпляр конфигурации веб сервера.

        Returns
            WebServerConfig: объект с настройками веб сервера.

        """
        try:
            config = RestServerConfig()
        except Exception as e:
            logger.exception("Ошибка при загрузке конфигурации", error=str(e))
            raise
        return config

    @provide(scope=Scope.APP)
    def http_client_config(self) -> HTTPClientsConfig:
        """Создает и возвращает экземпляр конфигурации http клиентов.

        Returns
            HTTPClientsConfig: объект с настройками клиентов.

        """
        try:
            config = HTTPClientsConfig()
        except Exception as e:
            logger.exception("Ошибка при загрузке конфигурации", error=str(e))
            raise
        return config

    @provide(scope=Scope.APP)
    def grpc_server_config(self) -> GRPCServerCongig:
        """Создает и возвращает экземпляр конфигурации gRPC сервера.

        Returns
            GRPCServerCongig: объект с настройками gRPC сервера.

        """
        try:
            config = GRPCServerCongig()
        except Exception as e:
            logger.exception("Ошибка при загрузке конфигурации", error=str(e))
            raise
        return config

    @provide(scope=Scope.APP)
    def redis_config(self) -> RedisConfig:
        """Создает и возвращает экземпляр конфигурации подключения к redis.

        Returns
            RedisConfig: объект с настройками подключения к redis.

        """
        try:
            config = RedisConfig()
        except Exception as e:
            logger.exception("Ошибка при загрузке конфигурации", error=str(e))
            raise
        return config

    @provide(scope=Scope.APP)
    def kafka_config(self) -> KafkaConfig:
        """Создает и возвращает экземпляр конфигурации работы с кафкой.

        Returns
            KafkaConfig: объект с настройками работы с кафкой.

        """
        try:
            config = KafkaConfig()
        except Exception as e:
            logger.exception("Ошибка при загрузке конфигурации", error=str(e))
            raise
        return config

    @provide(scope=Scope.APP)
    def schema_registry_config(self) -> SchemaRegistryConfig:
        """Создает и возвращает экземпляр конфигурации подключения к schema registry.

        Returns
            SchemaRegistryConfig: объект с настройками подключения к schema registry.

        """
        try:
            config = SchemaRegistryConfig()
        except Exception as e:
            logger.exception("Ошибка при загрузке конфигурации", error=str(e))
            raise
        return config
