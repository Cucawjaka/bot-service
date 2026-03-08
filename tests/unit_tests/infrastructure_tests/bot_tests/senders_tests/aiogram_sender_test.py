import pytest
from aiogram import Bot
from pytest_mock import MockerFixture

from domain.notification import Notification
from infrastructure.bot.senders.aiogram_sender import AiogramSender


@pytest.mark.asyncio
async def test_send(mocker: MockerFixture) -> None:
    """Тестирует отправку сообщений пользователям."""
    bot = mocker.Mock(spec=Bot)
    send_mock = bot.send_message = mocker.AsyncMock()

    sender = AiogramSender(bot)
    notification = Notification(chat_id=1, url="example.com", message="test")

    await sender.send(notification)

    send_mock.assert_awaited_once_with(chat_id=1, text="test")
