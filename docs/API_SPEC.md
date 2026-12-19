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

- `client_id` identifies the caller on every control request. A self-asserted
  id alone is not trusted; it must match the configured allowlist.
- An empty `allowed_clients` list denies every client by default. The literal
  `"*"` only unlocks an open LAN development setup.
- `admin_clients` are privileged identities allowed to clear an emergency
  stop; they do not need a regular allowlist entry.
- There is no arbitrary shell execution endpoint and no raw GPIO write endpoint.
- `robot_backend` selects the HAL root: `mock` (default, fully in-memory) or
  `yahboom` (Raspbot adapter). The yahboom backend still runs on an in-memory
  transport until the real I2C bus and GPIO mapping are verified on the car.

## 3. HTTP endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Service health, control/safety status, devices, plugins |
| GET | `/api/v1/devices` | List registered HAL devices |
| POST | `/api/v1/control/request` | Acquire the control lease |
| POST | `/api/v1/control/release` | Release the current lease |
| POST | `/api/v1/control/heartbeat` | Refresh the current lease |
| POST | `/api/v1/command` | Dispatch one validated command |
| POST | `/api/v1/safety/estop/clear` | Authorized emergency-stop recovery (admin only) |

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
| `motor.drive` | `linear`, `angular` ∈ [-1, 1] | yes | Speed clamped to safety ceiling; blocked when stopped/locked |
| `motor.stop` | — | no | Safety action; cuts motor output |
| `servo.set` | `channel` 0–15, `angle` 0–180 | yes | Blocked when stopped/locked |
| `sensor.read` | — | no | Returns latest sensor readings |
| `camera.capture` | — | no | 404 `not_found` when no camera; driver failure returns 422 |
| `safety.estop` | — | no | Independent emergency stop; cannot be cleared by a normal Agent command |

### 3.4 Emergency-stop recovery

`POST /api/v1/safety/estop/clear` requires an `admin_clients` identity. On
success the active control lease is dropped: the previous controller must
re-request control before driving again. Clearing the stop never replays or
restores a queued motion command.

## 4. Error codes

| Code | HTTP status | Meaning |
| --- | --- | --- |
| `validation_error` | 422 | Schema / range / type validation failed |
| `unauthorized` | 401 | Client unknown or not allowed |
| `control_busy` | 409 | Another client holds the motion lease |
| `safety_locked` | 423 | Estop or safety lockout active |
| `not_found` | 404 | Device or resource missing |
| `hardware_unavailable` | 503 | Required bus or device not configured on this host |
| `internal_error` | 500 | Unhandled internal failure |

## 5. WebSocket

Endpoint: `/ws?client_id=<id>`.

- The same allowlist check as the HTTP API applies on connect. An unauthorized
  client is closed with policy-violation code 4003 and cannot subscribe.
- On connect, the Core sends a `state` message:

```json
{ "type": "state", "control": { ... }, "safety": { ... } }
```

- Client sends `{ "type": "heartbeat" }` to refresh the lease. The Core
  replies with a `lease` message carrying the refreshed lease info.
- On disconnect, only a client that currently holds the lease triggers a lease
  release and disconnect stop. An idle client dropping does not affect other
  sessions or cut the robot.

## 6. Protocol evolution

- `api_version` in the envelope defaults to `"1"`.
- Breaking changes bump the major version; old clients must be rejected
  explicitly instead of silently misrouted.
