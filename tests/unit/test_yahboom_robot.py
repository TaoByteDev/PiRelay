"""Yahboom Raspbot HAL adapter tests.

All hardware access goes through the in-memory transport here; no real bus,
pin or motor signal is touched.
"""

import pytest
from pirelay.config.settings import Settings
from pirelay.core.errors import HardwareUnavailableError
from pirelay.hardware.yahboom import (
    InMemoryTransport,
    RaspbotRobot,
    UnavailableTransport,
)
from pirelay.server.runtime import build_runtime


def test_device_inventory() -> None:
    robot = RaspbotRobot()
    assert len(robot.motors) == 2
    assert len(robot.servos) == 2
    assert len(robot.sensors) == 3
    assert len(robot.cameras) == 1
    assert len(robot.all_devices()) == 8
    assert [motor.device_id for motor in robot.motors] == [
        "motor-left-train",
        "motor-right-train",
    ]


@pytest.mark.asyncio
async def test_differential_split_recorded_on_transport() -> None:
    transport = InMemoryTransport()
    robot = RaspbotRobot(transport)
    await robot.motors[0].drive(0.5, 0.2)
    await robot.motors[1].drive(0.5, 0.2)
    assert transport.side_speeds["left"] == pytest.approx(0.3)
    assert transport.side_speeds["right"] == pytest.approx(0.7)


@pytest.mark.asyncio
async def test_side_speed_clamped_to_unit_range() -> None:
    transport = InMemoryTransport()
    robot = RaspbotRobot(transport)
    await robot.motors[0].drive(2.0, 0.0)
    await robot.motors[1].drive(2.0, 0.0)
    assert transport.side_speeds["left"] == 1.0
    assert transport.side_speeds["right"] == 1.0


@pytest.mark.asyncio
async def test_stop_zeroes_both_trains() -> None:
    transport = InMemoryTransport()
    robot = RaspbotRobot(transport)
    await robot.motors[0].drive(0.6, 0.0)
    await robot.motors[1].drive(0.6, 0.0)
    await robot.emergency_stop()
    assert robot.estop is True
    assert transport.side_speeds["left"] == 0.0
    assert transport.side_speeds["right"] == 0.0


@pytest.mark.asyncio
async def test_servo_position_delegated_to_transport() -> None:
    transport = InMemoryTransport()
    robot = RaspbotRobot(transport)
    await robot.servos[0].set_angle(0, 35.0)
    await robot.servos[1].set_angle(1, -10.0)
    assert transport.servo_positions[0] == 35.0
    assert transport.servo_positions[1] == -10.0


@pytest.mark.asyncio
async def test_sensor_readings_delegate_to_transport() -> None:
    robot = RaspbotRobot()
    ranging = await robot.sensors[0].read()
    obstacle = await robot.sensors[1].read()
    tracker = await robot.sensors[2].read()
    assert ranging["distance_cm"] == pytest.approx(32.5)
    assert obstacle["obstacle_detected"] == 0.0
    assert list(tracker) == ["tracker_l", "tracker_lr", "tracker_rl", "tracker_r"]


@pytest.mark.asyncio
async def test_capture_delegates_to_transport() -> None:
    robot = RaspbotRobot()
    frame = await robot.cameras[0].capture()
    assert frame == b""


@pytest.mark.asyncio
async def test_unavailable_transport_raises_on_every_action() -> None:
    robot = RaspbotRobot(UnavailableTransport())
    with pytest.raises(HardwareUnavailableError):
        await robot.motors[0].drive(0.3, 0.0)
    with pytest.raises(HardwareUnavailableError):
        await robot.servos[0].set_angle(0, 10.0)
    with pytest.raises(HardwareUnavailableError):
        await robot.sensors[0].read()
    with pytest.raises(HardwareUnavailableError):
        await robot.cameras[0].capture()


def test_runtime_backend_selection() -> None:
    mock_runtime = build_runtime(Settings(allowed_clients=["a"]))
    assert not isinstance(mock_runtime.robot, RaspbotRobot)

    yahboom_runtime = build_runtime(
        Settings(allowed_clients=["a"], robot_backend="yahboom")
    )
    assert isinstance(yahboom_runtime.robot, RaspbotRobot)
