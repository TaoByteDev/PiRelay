"""WebSocket real-time channel tests."""

import pytest
from fastapi.testclient import TestClient
from pirelay.server.runtime import Runtime
from starlette.websockets import WebSocketDisconnect


def test_ws_state_and_heartbeat(client: TestClient) -> None:
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    with client.websocket_connect("/ws?client_id=a") as ws:
        state = ws.receive_json()
        assert state["type"] == "state"
        ws.send_json({"type": "heartbeat"})
        lease = ws.receive_json()
        assert lease["type"] == "lease"
        assert lease["data"]["client_id"] == "a"


def test_ws_rejects_unauthorized_client(client: TestClient) -> None:
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws?client_id=intruder"):
            pass


def test_idle_client_disconnect_does_not_stop_robot(client: TestClient, runtime: Runtime) -> None:
    # "a" holds the lease and drives the motor.
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    client.post(
        "/api/v1/command",
        json={
            "request_id": "w1",
            "client_id": "a",
            "command": "motor.drive",
            "params": {"linear": 0.4, "angular": 0.0},
        },
    )
    # An idle allowed client connects and drops; this must not touch the robot.
    with client.websocket_connect("/ws?client_id=b"):
        pass
    assert runtime.robot.motors[0].linear == 0.4
    assert runtime.control.status().client_id == "a"


def test_holder_disconnect_releases_lease_and_stops_robot(
    client: TestClient, runtime: Runtime
) -> None:
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    client.post(
        "/api/v1/command",
        json={
            "request_id": "w2",
            "client_id": "a",
            "command": "motor.drive",
            "params": {"linear": 0.4, "angular": 0.0},
        },
    )
    with client.websocket_connect("/ws?client_id=a"):
        pass
    assert runtime.control.status().client_id is None
    assert runtime.robot.motors[0].linear == 0.0
