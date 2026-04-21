from collections.abc import Sequence

from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from di.providers.aiogram import AiogramProvider as CustomAiogramProvider
from di.providers.config import ConfigProvider
from di.providers.inbox_repository import InboxRepositoriesProvider
from di.providers.kafka import KafkaProvider
from di.providers.rest_repositories import RestRepositoriesProvider
from di.providers.services import ServicesProvider
from di.providers.supervisor import SupervisorProvider
from di.providers.use_cases import UseCasesProvider


def create_container(  # noqa: PLR0913
    *,
    aiogram_provider: Provider | None = None,
    config_provider: Provider | None = None,
    bot_repositories_provider: Provider | None = None,
    inbox_repository_provider: Provider | None = None,
    services_provider: Provider | None = None,
    use_cases_provider: Provider | None = None,
    kafka_provider: Provider | None = None,
    supervisor_provider: Provider | None = None,
    extra_providers: Sequence[Provider] = (),
) -> AsyncContainer:
    """Создает IoC контейнер."""
    return make_async_container(
        aiogram_provider or CustomAiogramProvider(),
        config_provider or ConfigProvider(),
        bot_repositories_provider or RestRepositoriesProvider(),
        inbox_repository_provider or InboxRepositoriesProvider(),
        services_provider or ServicesProvider(),
        use_cases_provider or UseCasesProvider(),
        kafka_provider or KafkaProvider(),
        supervisor_provider or SupervisorProvider(),
        FastapiProvider(),
        *extra_providers,
    )
