import pytest

from application.services.command import CommandService


def test_help(command_service: CommandService) -> None:
    """Тест для проверки метода help в CommandService."""
    assert command_service.help() == (
        "Доступные команды:\n/start: Запуск бота\n/help: "
        "Получение справки по доступным командам"
    )


def test_start(command_service: CommandService) -> None:
    """Тест для проверки метода start в CommandService."""
    assert command_service.start() == (
        "Добро пожаловать! Это бот который пока что ничего не умеет, "
        "но в будущем будет помогать вам отслеживать все уведомления."
        " Используйте /help чтобы посмотреть доступные команды"
    )


@pytest.mark.parametrize(
    ("command", "expected_result"),
    [
        (
            "unknown",
            (
                "Неизвестная команда unknown, используйте /help, "
                "чтобы просмотреть список доступных команд"
            ),
        ),
        (
            None,
            (
                "Неподдерживаемый тип сообщения, используйте /help, "
                "чтобы просмотреть список доступных команд"
            ),
        ),
    ],
)
def test_unknown_command(
    command_service: CommandService, command: str | None, expected_result: str
) -> None:
    """Тест для проверки метода unknown_command в CommandService."""
    assert command_service.unknown_command(command) == expected_result
