# API Specification (v1)

Base URL: `http://<robot>:8900` (LAN only). All JSON bodies use UTF-8.

## 1. Response envelope

Every HTTP response returns:

```json
{
  "request_id": "r1",
  "ok": true,
  "status": "ok",
  "data": {},
  "error": null,
  "timestamp": "2026-12-19T08:00:00Z"
}
```

On failure: `ok` is `false`, `error` carries `code` and `message`, `data` is
`null`.

## 2. Authentication

- `client_id` identifies the caller on every control request.
- If `allowed_clients` is configured in settings, any id not on the list gets
  HTTP 401 `unauthorized`. An empty allowlist means all local clients are
  accepted (development only).
- There is no arbitrary shell execution endpoint and no raw GPIO write endpoint.

## 3. HTTP endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Service health, control/safety status, devices, plugins |
| GET | `/api/v1/devices` | List registered HAL devices |
| POST | `/api/v1/control/request` | Acquire the control lease |
| POST | `/api/v1/control/release` | Release the current lease |
| POST | `/api/v1/control/heartbeat` | Refresh the current lease |
| POST | `/api/v1/command` | Dispatch one validated command |

### 3.1 Control request

```json
{ "client_id": "agent-1", "mode": "agent", "label": "workstation" }
```

`mode` is `manual` or `agent`. Returns the lease info. If another client
holds the lease: 409 `control_busy`.

### 3.2 Command envelope

```json
{
  "request_id": "r2",
  "client_id": "agent-1",
  "command": "motor.drive",
  "params": { "linear": 0.3, "angular": -0.1 },
  "api_version": "1"
}
```

### 3.3 Command table

| Command | Params | Lease required | Notes |
| --- | --- | --- | --- |
| `motor.drive` | `linear`, `angular` ∈ [-1, 1] | yes | Speed clamped to safety ceiling |
| `motor.stop` | — | yes | Cut motor output |
| `servo.set` | `channel` 0–15, `angle` 0–180 | yes | |
| `sensor.read` | — | no | Returns latest sensor readings |
| `camera.capture` | — | no | Phase 2; mock returns frame count |
| `safety.estop` | — | no | Independent emergency stop; cannot be cleared by a normal Agent command |

## 4. Error codes

| Code | HTTP status | Meaning |
| --- | --- | --- |
| `validation_error` | 422 | Schema / range / type validation failed |
| `unauthorized` | 401 | Client unknown or not allowed |
| `control_busy` | 409 | Another client holds the motion lease |
| `safety_locked` | 423 | Estop or safety lockout active |
| `not_found` | 404 | Device or resource missing |
| `internal_error` | 500 | Unhandled internal failure |

## 5. WebSocket

Endpoint: `/ws?client_id=<id>`.

- On connect, the Core sends a `state` message:

```json
{ "type": "state", "control": { ... }, "safety": { ... } }
```

- Client sends `{ "type": "heartbeat" }` to refresh the lease. The Core
  replies with a `lease` message carrying the refreshed lease info.
- On disconnect, the Core runs disconnect stop (motors cut).

## 6. Protocol evolution

- `api_version` in the envelope defaults to `"1"`.
- Breaking changes bump the major version; old clients must be rejected
  explicitly instead of silently misrouted.
