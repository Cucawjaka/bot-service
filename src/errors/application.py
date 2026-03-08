from errors.programm_error import ProgrammError


class ApplicationError(ProgrammError):
    """Базовое исключение для ошибок, возникающих в слое приложения."""


class ChatIsAlreadyRegisterError(ApplicationError):
    """Исключение, возникающее при попытке создать чат, который уже существует."""


class LinkIsAlreadyTrackedError(ApplicationError):
    """Исключение, при попытке добавить ссылку, которая уже отслеживается."""


class ChatDoesNotExistError(ApplicationError):
    """Исключение, возникающее при попытке взаимодействия с несуществующим чатом."""


class NotFoundError(ApplicationError):
    """При попытке взаимодействия с сущностью, которая не существует."""


class IntegrationError(ApplicationError):
    """Исключение, возникающее при ошибках интеграции с внешними сервисами."""


class LinkIsNotSupportedError(ApplicationError):
    """При попытке работы с неподдерживаемой ссылкой."""


class LinkIsIncorrectError(ApplicationError):
    """При ошибке получения уведомлений по ссылке."""
