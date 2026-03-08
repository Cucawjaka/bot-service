from collections.abc import AsyncGenerator

from aiogram import Bot
from dishka import Provider, Scope, provide

from application.interfaces.notification_sender import INotificationSender
from config import TelegramConfig
from infrastructure.bot.senders.aiogram_sender import AiogramSender


class AiogramProvider(Provider):
    """Провайдер для разрешения зависимостей, связанный с aiogram."""

    @provide(scope=Scope.REQUEST)
    def aiogram_sender(self, bot: Bot) -> INotificationSender:
        """Фабрика для создания экземпляра AiogramSender.

        Args:
            bot (Bot): экземпляр телеграм бота

        Returns:
            AiogramSender: экземпляр AiogramSender.

        """
        return AiogramSender(bot=bot)

    @provide(scope=Scope.APP)
    async def bot(self, config: TelegramConfig) -> AsyncGenerator[Bot, None]:
        """Фабрика для создания экземпляра телеграм бота.

        Args:
            config (TelegramConfig): конфиг телеграма

        Returns:
            Bot: экземпляр Bot.

        """
        bot = Bot(token=config.bot_token.get_secret_value())
        try:
            yield bot
        finally:
            await bot.session.close()
