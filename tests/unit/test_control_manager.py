"""Control lease manager tests."""

import time

import pytest
from pirelay.control.manager import ControlManager
from pirelay.core.enums import ControlMode
from pirelay.core.errors import ControlBusyError, UnauthorizedError
from pirelay.core.models import ClientIdentity


def _identity(client_id: str) -> ClientIdentity:
    return ClientIdentity(client_id=client_id, mode=ControlMode.AGENT)


def test_request_and_conflict() -> None:
    manager = ControlManager(15.0)
    manager.request(_identity("a"))
    with pytest.raises(ControlBusyError):
        manager.request(_identity("b"))


def test_release() -> None:
    manager = ControlManager(15.0)
    manager.request(_identity("a"))
    manager.release("a")
    assert manager.status().state == "idle"


def test_release_other_client_rejected() -> None:
    manager = ControlManager(15.0)
    manager.request(_identity("a"))
    with pytest.raises(UnauthorizedError):
        manager.release("b")


def test_heartbeat_refreshes_lease() -> None:
    manager = ControlManager(15.0)
    manager.request(_identity("a"))
    lease = manager.heartbeat("a")
    assert lease.client_id == "a"


def test_lease_expires_without_heartbeat() -> None:
    manager = ControlManager(0.05)
    manager.request(_identity("a"))
    time.sleep(0.1)
    assert manager.holds("a") is False
