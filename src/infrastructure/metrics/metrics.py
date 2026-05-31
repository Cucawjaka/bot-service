import time
from collections.abc import Callable, Coroutine
from functools import wraps
from typing import Any, ParamSpec, TypeVar

from prometheus_client import Counter, Histogram

P = ParamSpec("P")
R = TypeVar("R")

COMMAND_REQUEST_COUNTER = Counter(
    name="command_requests_total",
    documentation="Счетчик обработанных команд в боте",
    labelnames=["command"],
)

USER_MESSAGES_COUNTER = Counter(
    name="user_messages_total",
    documentation="Количество пользовательских сообщений в секунду",
)

COMMAND_DURATION_MS = Histogram(
    name="command_duration_ms_total",
    documentation="Длительность одной операции в миллисекундах",
    labelnames=["scope", "scope_type"],
    buckets=[5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 30000],
)

SEND_NOTIFICATION_COUNTER = Counter(
    name="sent_notification_total", documentation="Счетчик отправленных нотификаций"
)


def observe_command_duration(
    scope: str, scope_type: str
) -> Callable[
    [Callable[P, Coroutine[Any, Any, R]]], Callable[P, Coroutine[Any, Any, R]]
]:
    """Рассчитывает время запроса к scrapper service."""

    def decorator(
        func: Callable[P, Coroutine[Any, Any, R]],
    ) -> Callable[P, Coroutine[Any, Any, R]]:
        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start_time = time.monotonic()

            try:
                return await func(*args, **kwargs)
            finally:
                COMMAND_DURATION_MS.labels(scope=scope, scope_type=scope_type).observe(
                    (time.monotonic() - start_time) * 1000
                )

        return wrapper

    return decorator
