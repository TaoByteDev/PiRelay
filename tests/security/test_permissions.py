"""Authentication, validation and refusal tests."""

from fastapi.testclient import TestClient
from pirelay.config.settings import Settings
from pirelay.server.runtime import build_runtime


def test_unknown_client_rejected() -> None:
    runtime = build_runtime(Settings(allowed_clients=["allowed-1"], admin_clients=["admin"]))
    client = TestClient(runtime.app)
    response = client.post(
        "/api/v1/control/request",
        json={"client_id": "intruder", "mode": "agent"},
    )
    assert response.status_code == 401


def test_empty_allowlist_denies_all() -> None:
    runtime = build_runtime(Settings(allowed_clients=[], admin_clients=[]))
    client = TestClient(runtime.app)
    response = client.post(
        "/api/v1/control/request",
        json={"client_id": "a", "mode": "agent"},
    )
    assert response.status_code == 401


def test_unauthorized_cannot_send_motion_command(client) -> None:
    response = client.post(
        "/api/v1/command",
        json={
            "request_id": "r4",
            "client_id": "intruder",
            "command": "motor.drive",
            "params": {"linear": 0.3, "angular": 0.0},
        },
    )
    assert response.status_code == 401


def test_non_admin_cannot_clear_estop(client) -> None:
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    client.post(
        "/api/v1/command",
        json={"request_id": "p1", "client_id": "a", "command": "safety.estop"},
    )
    response = client.post("/api/v1/safety/estop/clear", json={"client_id": "a"})
    assert response.status_code == 401


def test_admin_clear_estop_drops_lease_and_requires_re_request(client) -> None:
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    client.post(
        "/api/v1/command",
        json={"request_id": "p2", "client_id": "a", "command": "safety.estop"},
    )
    response = client.post("/api/v1/safety/estop/clear", json={"client_id": "admin"})
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["control"]["state"] == "idle"
    # After recovery the old lease is gone: a drive command is refused again.
    retry = client.post(
        "/api/v1/command",
        json={
            "request_id": "p3",
            "client_id": "a",
            "command": "motor.drive",
            "params": {"linear": 0.3, "angular": 0.0},
        },
    )
    assert retry.status_code == 409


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
        json={
            "request_id": "r5",
            "client_id": "a",
            "command": "motor.warp",
            "params": {},
        },
    )
    assert response.status_code == 422
