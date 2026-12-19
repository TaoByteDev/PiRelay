"""Safety manager tests."""

import pytest
from pirelay.core.errors import SafetyLockedError, UnauthorizedError
from pirelay.hardware.mocks.mock_robot import MockRobot
from pirelay.safety.manager import SafetyManager


@pytest.mark.asyncio
async def test_clamp_speed_to_ceiling() -> None:
    robot = MockRobot()
    safety = SafetyManager(0.6, robot)
    linear, angular = safety.clamp_speed(0.9, -0.9)
    assert linear == 0.6
    assert angular == -0.6


@pytest.mark.asyncio
async def test_estop_blocks_motion() -> None:
    robot = MockRobot()
    safety = SafetyManager(0.6, robot)
    await safety.emergency_stop()
    with pytest.raises(SafetyLockedError):
        safety.clamp_speed(0.5, 0.0)


@pytest.mark.asyncio
async def test_estop_blocks_servo() -> None:
    robot = MockRobot()
    safety = SafetyManager(0.6, robot)
    await safety.emergency_stop()
    with pytest.raises(SafetyLockedError):
        safety.ensure_motion_allowed()


def test_clear_estop_requires_authorization() -> None:
    robot = MockRobot()
    safety = SafetyManager(0.6, robot)
    safety.estop = True
    with pytest.raises(UnauthorizedError):
        safety.clear_estop(False)
    safety.clear_estop(True)
    assert safety.estop is False


@pytest.mark.asyncio
async def test_clear_estop_does_not_restore_previous_motion() -> None:
    robot = MockRobot()
    safety = SafetyManager(0.6, robot)
    await robot.motors[0].drive(0.5, 0.0)
    await safety.emergency_stop()
    # Clearing the stop must not replay the earlier drive command.
    safety.clear_estop(True)
    assert robot.motors[0].linear == 0.0
    assert robot.motors[0].angular == 0.0


@pytest.mark.asyncio
async def test_disconnect_stop_cuts_motion() -> None:
    robot = MockRobot()
    safety = SafetyManager(0.6, robot)
    await robot.motors[0].drive(0.5, 0.0)
    await safety.disconnect_stop()
    assert robot.motors[0].linear == 0.0
