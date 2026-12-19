"""Mock hardware behavior tests."""

import pytest
from pirelay.hardware.mocks.mock_robot import MockRobot


@pytest.mark.asyncio
async def test_motor_drive_and_stop() -> None:
    robot = MockRobot()
    motor = robot.motors[0]
    await motor.drive(0.5, -0.2)
    assert motor.linear == 0.5
    await motor.stop()
    assert motor.linear == 0.0
    assert motor.angular == 0.0


@pytest.mark.asyncio
async def test_sensor_read() -> None:
    robot = MockRobot()
    readings = await robot.sensors[0].read()
    assert readings["distance_cm"] == 32.5


@pytest.mark.asyncio
async def test_emergency_stop() -> None:
    robot = MockRobot()
    await robot.emergency_stop()
    assert robot.estop is True
    assert robot.motors[0].linear == 0.0
