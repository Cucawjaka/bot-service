import pytest

from application.services.command import CommandService


@pytest.fixture
def command_service() -> CommandService:
    """Фикстура для создания экземпляра CommandService с предопределенными командами."""
    command_service = CommandService()
    command_service._commands = [
        {"command": "start", "description": "Запуск бота"},
        {
            "command": "help",
            "description": "Получение справки по доступным командам",
        },
    ]

    return command_service
