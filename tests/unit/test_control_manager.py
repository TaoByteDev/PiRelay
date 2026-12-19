"""Control lease manager tests."""

import time

import pytest
from pirelay.control.manager import ControlManager
from pirelay.core.enums import ControlMode
from pirelay.core.errors import ControlBusyError, UnauthorizedError
from pirelay.core.models import ClientIdentity


def _identity(client_id: str) -> ClientIdentity:
    return ClientIdentity(client_id=client_id, mode=ControlMode.AGENT)


async def test_request_and_conflict() -> None:
    manager = ControlManager(15.0, 10.0)
    await manager.request(_identity("a"))
    with pytest.raises(ControlBusyError):
        await manager.request(_identity("b"))


async def test_release() -> None:
    manager = ControlManager(15.0, 10.0)
    await manager.request(_identity("a"))
    await manager.release("a")
    assert manager.status().state == "idle"


async def test_release_other_client_rejected() -> None:
    manager = ControlManager(15.0, 10.0)
    await manager.request(_identity("a"))
    with pytest.raises(UnauthorizedError):
        await manager.release("b")


async def test_heartbeat_refreshes_lease_deadline() -> None:
    manager = ControlManager(15.0, 10.0)
    await manager.request(_identity("a"))
    lease_before = manager.status()
    time.sleep(0.05)
    lease = await manager.heartbeat("a")
    assert lease.client_id == "a"
    assert lease.expires_at is not None
    assert lease.expires_at > lease_before.expires_at


async def test_heartbeat_from_non_holder_rejected() -> None:
    manager = ControlManager(15.0, 10.0)
    await manager.request(_identity("a"))
    with pytest.raises(ControlBusyError):
        await manager.heartbeat("b")


async def test_lease_expires_without_heartbeat() -> None:
    manager = ControlManager(30.0, 0.05)
    await manager.request(_identity("a"))
    time.sleep(0.1)
    assert await manager.holds("a") is False


async def test_expiry_triggers_safety_stop_callback() -> None:
    stopped = False

    async def on_expired() -> None:
        nonlocal stopped
        stopped = True

    manager = ControlManager(30.0, 0.05, on_expired=on_expired)
    await manager.request(_identity("a"))
    time.sleep(0.1)
    assert await manager.holds("a") is False
    assert stopped is True


async def test_expiry_uses_heartbeat_timeout_not_lease_window() -> None:
    # Long lease window but a short heartbeat timeout: the lease must still
    # be reclaimed by the heartbeat deadline.
    manager = ControlManager(60.0, 0.05)
    await manager.request(_identity("a"))
    time.sleep(0.1)
    assert await manager.holds("a") is False
