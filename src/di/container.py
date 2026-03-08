from collections.abc import Sequence

from dishka import AsyncContainer, Provider, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from di.providers.aiogram import AiogramProvider as CustomAiogramProvider
from di.providers.config import ConfigProvider
from di.providers.rest_repositories import RestRepositoriesProvider
from di.providers.services import ServicesProvider
from di.providers.use_cases import UseCasesProvider


def create_container(
    *,
    aiogram_provider: Provider | None = None,
    config_provider: Provider | None = None,
    repositories_provider: Provider | None = None,
    services_provider: Provider | None = None,
    use_cases_provider: Provider | None = None,
    extra_providers: Sequence[Provider] = (),
) -> AsyncContainer:
    """Создает IoC контейнер."""
    return make_async_container(
        aiogram_provider or CustomAiogramProvider(),
        config_provider or ConfigProvider(),
        repositories_provider or RestRepositoriesProvider(),
        services_provider or ServicesProvider(),
        use_cases_provider or UseCasesProvider(),
        FastapiProvider(),
        *extra_providers,
    )
