import pytest
from pytest_mock import AsyncMockType, MockerFixture

from infrastructure.notify_workers_supervisor import NotifyRunnersSupervisor
from infrastructure.runners.notify import NotifyRunner


def test_assign_partition(
    notify_runner_supervisor: NotifyRunnersSupervisor,
    mock_container: AsyncMockType,
    mocker: MockerFixture,
) -> None:
    """Проверяет корректное выделение воркера и очереди для обработки партиции."""
    notify_runner_supervisor.start(mock_container)

    runner = mocker.Mock(spec=NotifyRunner)
    mocker.patch(
        "infrastructure.notify_workers_supervisor.NotifyRunner"
    ).return_value = runner

    notify_runner_supervisor.assign_partition(1)

    assert len(notify_runner_supervisor._queues) == 1
    assert notify_runner_supervisor._runners[1] == runner
    runner.start.assert_called_once()


@pytest.mark.asyncio
async def test_revoke_partition(
    notify_runner_supervisor: NotifyRunnersSupervisor,
    mock_container: AsyncMockType,
    mocker: MockerFixture,
) -> None:
    """Проверяет корретный отзыв партиции."""
    notify_runner_supervisor.start(mock_container)

    runner = mocker.Mock(spec=NotifyRunner)
    mocker.patch(
        "infrastructure.notify_workers_supervisor.NotifyRunner"
    ).return_value = runner

    notify_runner_supervisor.assign_partition(1)

    await notify_runner_supervisor.revoke_partition(1)

    assert notify_runner_supervisor.get_queue(1) is None
    assert notify_runner_supervisor._runners == {}
    runner.revoke.assert_awaited_once()


@pytest.mark.asyncio
async def test_lost_partition(
    notify_runner_supervisor: NotifyRunnersSupervisor,
    mock_container: AsyncMockType,
    mocker: MockerFixture,
) -> None:
    """Проверяет отзыв партиции."""
    notify_runner_supervisor.start(mock_container)

    runner = mocker.Mock(spec=NotifyRunner)
    mocker.patch(
        "infrastructure.notify_workers_supervisor.NotifyRunner"
    ).return_value = runner

    notify_runner_supervisor.assign_partition(1)

    await notify_runner_supervisor.lost_partition(1)

    assert notify_runner_supervisor.get_queue(1) is None
    assert notify_runner_supervisor._runners == {}
    runner.stop.assert_awaited_once()
