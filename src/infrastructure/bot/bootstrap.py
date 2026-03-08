from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.strategy import FSMStrategy
from dishka import AsyncContainer
from dishka.integrations.aiogram import setup_dishka

from infrastructure.bot.handlers.core_router import core_router
from infrastructure.bot.handlers.links_router import links_router
from infrastructure.bot.handlers.links_track_router import links_track_router
from infrastructure.bot.middlewares.log import LogMiddleware


def create_dispatcher(container: AsyncContainer) -> Dispatcher:
    """Создает диспетчер aiogram.

    Args:
        container (AsyncContainer): IoC контейнер

    Returns:
        Dispatcher: диспетчер aiogram

    """
    dp: Dispatcher = Dispatcher(
        storage=MemoryStorage(),
        fsm_strategy=FSMStrategy.USER_IN_CHAT,
    )
    dp.message.middleware(LogMiddleware())

    dp.include_router(links_router)
    dp.include_router(links_track_router)
    dp.include_router(core_router)

    setup_dishka(container=container, router=dp, auto_inject=True)

    return dp
