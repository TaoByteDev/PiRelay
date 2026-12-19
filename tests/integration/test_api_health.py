"""API health and basic command flow integration tests."""


def test_health(client) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["data"]["status"] == "ok"


def test_devices_listed(client) -> None:
    response = client.get("/api/v1/devices")
    assert response.status_code == 200
    devices = response.json()["data"]["devices"]
    # 2 motors + 2 servos + 1 sensor + 1 camera
    assert len(devices) == 6


def test_motion_requires_control_lease(client) -> None:
    response = client.post(
        "/api/v1/command",
        json={
            "request_id": "r1",
            "client_id": "a",
            "command": "motor.drive",
            "params": {"linear": 0.3, "angular": 0.0},
        },
    )
    assert response.status_code == 409


def test_request_control_then_drive(client) -> None:
    response = client.post(
        "/api/v1/control/request",
        json={"client_id": "a", "mode": "agent"},
    )
    assert response.status_code == 200
    response = client.post(
        "/api/v1/command",
        json={
            "request_id": "r2",
            "client_id": "a",
            "command": "motor.drive",
            "params": {"linear": 0.3, "angular": -0.1},
        },
    )
    assert response.status_code == 200
    assert response.json()["data"]["linear"] == 0.3


def test_estop_endpoint(client) -> None:
    response = client.post(
        "/api/v1/command",
        json={"request_id": "r3", "client_id": "a", "command": "safety.estop"},
    )
    assert response.status_code == 200
    assert response.json()["data"]["estop"] is True
