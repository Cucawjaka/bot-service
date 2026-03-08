class ProgrammError(Exception):
    """Базовое исключение приложения."""

    def __init__(self, msg: str) -> None:
        self.msg: str = msg
