from pathlib import Path
from typing import ClassVar, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"


class BaseConfig(BaseSettings):
    """Класс с базовыми настройками для конфигурации."""

    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=ENV_PATH, env_file_encoding="utf-8", extra="ignore"
    )


class AppConfig(BaseConfig):
    """Класс с конфигурацией для приложения."""

    test_mode: bool = Field(default=False)
    grpc_server_mode: bool = Field(default=False)
    monitoring_model: Literal["PULL", "PUSH"] = Field(default="PULL")
    grpc_client_mode: bool = Field(default=False)
    kafka_consumer_mode: bool = Field(default=False)


class TelegramConfig(BaseConfig):
    """Класс с конфигурацией для Telegram бота."""

    telegram_base_url: str = Field(default="https://api.telegram.org")
    bot_token: SecretStr = Field(default=...)


class RestServerConfig(BaseConfig):
    """Класс с конфигурацей для веб сервера."""

    rest_server_host: str = Field(default=...)
    rest_server_port: int = Field(default=...)

    metrics_port: int = Field(default=8011)


class GRPCServerCongig(BaseConfig):
    """Класс с конфигурацией для gRPC сервера."""

    grpc_server_endpoint: str = Field(default=...)


class HTTPClientsConfig(BaseConfig):
    """Класс с конфигурацией для http клиентов."""

    scrapper_rest_base_url: str = Field(default=...)
    scrapper_grpc_endpoint: str = Field(default=...)


class RedisConfig(BaseConfig):
    """Класс с конфигурацией для redis."""

    redis_host: str = Field(default=...)
    redis_port: int = Field(default=...)
    redis_password: SecretStr = Field(default=...)


class KafkaConfig(BaseConfig):
    """Класс с конфигурацией для кафки."""

    kafka_notification_topic_name: str = Field(default=...)
    kafka_notification_dlq_topic_name: str = Field(default=...)

    kafka_message_processing_retries_count: int = Field(default=3)

    kafka_bootstrap_servers: str = Field(default=...)

    @property
    def producer_config(self) -> dict[str, str | bool]:
        """Конфиг для подключения продьюсера к кафке."""
        return {
            "bootstrap.servers": self.kafka_bootstrap_servers,
            "acks": "all",
            "enable.idempotence": True,
            "client.id": "bot-service",
        }

    @property
    def consumer_config(self) -> dict[str, str | bool | int]:
        """Конфиг для подключения консьюмера к кафке."""
        return {
            "bootstrap.servers": self.kafka_bootstrap_servers,
            "group.id": "bot-service-notifications",
            "client.id": "bot-service",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
            "enable.auto.offset.store": False,
            "partition.assignment.strategy": "cooperative-sticky",
            "max.poll.interval.ms": 300000,
        }


class SchemaRegistryConfig(BaseConfig):
    """Класс с конфигурацией для подключения к schema registry."""

    schema_registry_host: str = Field(default=...)
    schema_registry_port: int = Field(default=...)

    @property
    def client_config(self) -> dict[str, str]:
        """Конфиг для подключения к schema registry."""
        return {
            "url": f"http://{self.schema_registry_host}:{self.schema_registry_port}",
        }


class MetricsConfig(BaseConfig):
    """Класс с настройками сбора метрик."""

    pushgateway_url: str = Field(default="http://pushgateway:9091")
    job: str = Field(default="bot-service")
    push_metrics_interval_s: int = Field(default=60)
