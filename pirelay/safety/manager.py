"""Safety manager guarding every motion command.

All motion passes through this layer before reaching the HAL. An emergency
stop stays active until an authorized recovery explicitly clears it; normal
Agent commands cannot release the stop.
"""

from pirelay.core.errors import SafetyLockedError, UnauthorizedError
from pirelay.hardware.base import Robot


class SafetyManager:
    """Applies speed limits, emergency stop and disconnect handling."""

    def __init__(self, max_speed: float, robot: Robot) -> None:
        self._max_speed = max_speed
        self._robot = robot
        self.estop = False
        self.locked = False

    def _guard(self) -> None:
        if self.estop or self.locked:
            raise SafetyLockedError("robot is emergency-stopped or safety-locked")

    def clamp_speed(self, linear: float, angular: float) -> tuple[float, float]:
        """Clamp normalized velocities to the configured speed ceiling."""

        self._guard()
        ceiling = self._max_speed
        clamped = (
            max(-ceiling, min(ceiling, linear)),
            max(-ceiling, min(ceiling, angular)),
        )
        return clamped

    async def emergency_stop(self) -> None:
        """Trigger emergency stop and cut all motor output."""

        self.estop = True
        await self._robot.emergency_stop()

    async def disconnect_stop(self) -> None:
        """Stop motion when a client disconnects; does not permanent-lock."""

        await self._robot.emergency_stop()

    def clear_estop(self, authorized: bool) -> None:
        """Clear the emergency stop. Requires an authorized privileged caller."""

        if not authorized:
            raise UnauthorizedError("emergency-stop recovery requires authorization")
        self.estop = False
        self.locked = False

    def status(self) -> dict[str, bool | float]:
        """Public safety state snapshot."""

        return {
            "estop": self.estop,
            "locked": self.locked,
            "max_speed": self._max_speed,
        }
