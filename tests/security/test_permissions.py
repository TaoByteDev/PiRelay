"""Authentication, validation and refusal tests."""

from fastapi.testclient import TestClient
from pirelay.config.settings import Settings
from pirelay.server.runtime import build_runtime


def test_unknown_client_rejected() -> None:
    runtime = build_runtime(Settings(allowed_clients=["allowed-1"]))
    client = TestClient(runtime.app)
    response = client.post(
        "/api/v1/control/request",
        json={"client_id": "intruder", "mode": "agent"},
    )
    assert response.status_code == 401


def test_out_of_range_params_rejected(client) -> None:
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    response = client.post(
        "/api/v1/command",
        json={
            "request_id": "r4",
            "client_id": "a",
            "command": "motor.drive",
            "params": {"linear": 2.0, "angular": 0.0},
        },
    )
    assert response.status_code == 422


def test_unknown_command_rejected(client) -> None:
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    response = client.post(
        "/api/v1/command",
        json={"request_id": "r5", "client_id": "a", "command": "motor.warp", "params": {}},
    )
    assert response.status_code == 422
