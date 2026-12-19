"""WebSocket real-time channel tests."""

from fastapi.testclient import TestClient


def test_ws_state_and_heartbeat(client: TestClient) -> None:
    client.post("/api/v1/control/request", json={"client_id": "a", "mode": "agent"})
    with client.websocket_connect("/ws?client_id=a") as ws:
        state = ws.receive_json()
        assert state["type"] == "state"
        ws.send_json({"type": "heartbeat"})
        lease = ws.receive_json()
        assert lease["type"] == "lease"
        assert lease["data"]["client_id"] == "a"
