"""Control lease manager.

Only one client may hold motion control at any moment. The lease deadline is
based on the most recent valid heartbeat, not the original acquisition time.
When the heartbeat deadline passes the lease is reclaimed and the registered
expiry callback performs a safety stop. A second client asking for control
while another holds it receives a busy conflict.
"""

from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta

from pirelay.core.enums import ControlState
from pirelay.core.errors import ControlBusyError, UnauthorizedError
from pirelay.core.models import ClientIdentity, LeaseInfo, utcnow

ExpiryCallback = Callable[[], Awaitable[None]]


class ControlManager:
    """Tracks who currently owns the motion control lease."""

    def __init__(
        self,
        lease_seconds: float,
        heartbeat_timeout_seconds: float,
        on_expired: ExpiryCallback | None = None,
    ) -> None:
        self._lease_seconds = lease_seconds
        self._heartbeat_timeout = heartbeat_timeout_seconds
        self._on_expired = on_expired
        self._client_id: str | None = None
        self._mode: str | None = None
        self._acquired_at: datetime | None = None
        self._heartbeat_at: datetime | None = None

    def _expires_at(self) -> datetime | None:
        if self._heartbeat_at is None:
            return None
        return self._heartbeat_at + timedelta(seconds=self._heartbeat_timeout)

    async def _sweep(self) -> None:
        """Reclaim a lease whose heartbeat deadline has passed."""

        expires = self._expires_at()
        if self._client_id is not None and expires is not None and utcnow() > expires:
            if self._on_expired is not None:
                await self._on_expired()
            self._reset()

    def _reset(self) -> None:
        self._client_id = None
        self._mode = None
        self._acquired_at = None
        self._heartbeat_at = None

    async def request(self, identity: ClientIdentity) -> LeaseInfo:
        """Grant control to ``identity`` or refuse it when busy."""

        await self._sweep()
        if self._client_id is not None and self._client_id != identity.client_id:
            raise ControlBusyError("another client currently holds control")
        if self._client_id is None:
            self._client_id = identity.client_id
            self._mode = identity.mode.value
            self._acquired_at = utcnow()
            self._heartbeat_at = self._acquired_at
        return self.status()

    async def release(self, client_id: str) -> LeaseInfo:
        """Release the caller's own lease."""

        if self._client_id is not None and self._client_id != client_id:
            raise UnauthorizedError("cannot release another client's lease")
        self._reset()
        return self.status()

    async def heartbeat(self, client_id: str) -> LeaseInfo:
        """Refresh the lease deadline for the current controller."""

        await self._sweep()
        if self._client_id != client_id:
            raise ControlBusyError("heartbeat rejected: not the current controller")
        self._heartbeat_at = utcnow()
        return self.status()

    def force_release(self) -> LeaseInfo:
        """Drop the active lease without an ownership check.

        Used by the authorized emergency-stop recovery flow, so the previous
        controller must re-acquire control before driving again.
        """

        self._reset()
        return self.status()

    async def holds(self, client_id: str) -> bool:
        """Return True when ``client_id`` currently holds the lease."""

        await self._sweep()
        return self._client_id == client_id

    def status(self) -> LeaseInfo:
        """Snapshot of the current lease state."""

        state = ControlState.IDLE if self._client_id is None else ControlState.HELD
        return LeaseInfo(
            state=state.value,
            client_id=self._client_id,
            mode=self._mode,  # type: ignore[arg-type]
            acquired_at=self._acquired_at,
            expires_at=self._expires_at(),
            heartbeat_at=self._heartbeat_at,
        )
