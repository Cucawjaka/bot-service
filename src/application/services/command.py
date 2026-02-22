class CommandService:
    """Класс для выполнения основных команд."""

    def __init__(self) -> None:
        self._commands: list[dict[str, str]] = [
            {"command": "start", "description": "Запуск бота"},
            {
                "command": "help",
                "description": "Получение справки по доступным командам",
            },
        ]

    @property
    def commands(self) -> list[dict[str, str]]:
        """Возвращает список доступных команд.

        Returns
        -------
            list[dict[str, str]]: список доступных команд

        """
        return self._commands

    def start(self) -> str:
        """Возвращает приветственное сообщение.

        Returns
        -------
            str: приветственное сообщение

        """
        return (
            "Добро пожаловать! Это бот который пока что ничего не умеет, "
            "но в будущем будет помогать вам отслеживать все уведомления."
            " Используйте /help чтобы посмотреть доступные команды"
        )

    def help(self) -> str:
        """Возвращает сообщение с описанием доступных команд.

        Returns
        -------
            str: текст с описанием доступных команд

        """
        text: str = "Доступные команды:\n" + "\n".join(
            f'/{command["command"]}: {command["description"]}'
            for command in self._commands
        )
        return text

    def unknown_command(self, command: str | None) -> str:
        """Вовзращает сообщение о неизвестной командеЫ.

        Args:
        ----
            command (str | None): сообщение от пользователя, не являющееся командой

        Returns:
        -------
            str: текст с сообщением о неизвестной команде

        """
        if command:
            return (
                f"Неизвестная команда {command}, используйте /help, "
                "чтобы просмотреть список доступных команд"
            )
        return (
            "Неподдерживаемый тип сообщения, используйте /help, "
            "чтобы просмотреть список доступных команд"
        )


command_service = CommandService()
