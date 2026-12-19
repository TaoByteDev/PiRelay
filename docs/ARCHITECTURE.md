# Architecture

## 1. Overview

PiRelay splits into two deployables:

- **PiRelay Client** — runs on the computer. Hosts the Agent SDK, the human
  browser panel (planned) and the connection manager.
- **PiRelay Core** — runs on the robot (Raspberry Pi 5 target). Exposes the
  HTTP/WebSocket API, owns the control lease, enforces safety and talks to
  hardware through the HAL.

The protocol between them is deliberately small: HTTP for requests and state
queries, WebSocket for real-time state and heartbeats.

## 2. Client components

| Component | Responsibility | Status |
| --- | --- | --- |
| Agent SDK | Python async API for Agents: request control, send commands, heartbeat, release | 已实现 (surface only) |
| Control Panel | Browser UI for manual driving, state feedback and estop | 计划中 |
| Connection Manager | Connect to the Core, detect drops, reconnect and resync state | 设计中 |
| Client Auth | Present client identity and mode to the Core | 已实现 (identity field) |

## 3. Core components

| Module | Responsibility |
| --- | --- |
| `api/` | FastAPI routes, request validation, response envelopes |
| `api/ws.py` | WebSocket endpoint: state broadcast, heartbeat channel |
| `control/` | Control lease: request, release, heartbeat, expiry, conflict detection |
| `safety/` | Estop, speed clamp, disconnect stop, safety lockout, authorized recovery |
| `hardware/` | HAL interfaces and mock drivers; business logic never imports a real driver directly |
| `devices/` | Public device registry built from the HAL robot |
| `plugins/` | Plugin descriptors, capability declaration and future lifecycle |
| `communication/` | Unified request/response envelopes and error codes |
| `config/` | YAML settings with safe LAN defaults |
| `logging/` | Structured logging helpers |
| `server/` | Composition root wiring everything together |

## 4. Request lifecycle

1. Client sends a `CommandEnvelope` (request id, client id, command, params,
   api version, timestamp).
2. API authorizes the client against the allowlist.
3. For motion commands, Control Manager checks the caller holds the lease.
4. Safety Manager validates and clamps the command before it reaches the HAL.
5. HAL driver executes the command on the device.
6. Core returns a `ResponseEnvelope` (ok flag, status, data or error).

## 5. Safety chain

- Every motion command passes through the Safety Manager; there is no path to
  the HAL that skips it.
- Estop cuts motor output and stays active until an authorized caller clears
  it. A normal Agent command cannot release the estop.
- A dropped client triggers disconnect stop; the lease itself expires when
  heartbeats stop.
- Speed is clamped to the configured ceiling on every drive command.

## 6. Hardware Abstraction Layer

Interfaces: `Robot`, `Motor`, `Servo`, `Sensor`, `Camera`.

Drivers register devices against these interfaces. No GPIO pin number, motor
driver board model or sensor part number is hard-coded in business logic;
those belong to a concrete driver package.

The `yahboom` package holds the Raspbot adapter: 4WD differential wheel
trains, two-degree-of-freedom pan/tilt bracket, ultrasonic + infrared
obstacle avoidance, four-channel infrared tracking and the FPV camera. It
delegates every vendor command to a transport; this round the transport is
in-memory. The real I2C bus number, board address and GPIO mapping are enabled
only after verification on the physical car.

## 7. Plugin design (planned)

- Each plugin declares a descriptor: name, version, description, capabilities.
- Lifecycle: register → initialize → serve → teardown.
- Error isolation: a failing plugin is contained at the boundary and cannot
  crash the Core.
- Permission boundaries are enforced per capability; plugin loading and
  sandboxing are Phase 1 work.

## 8. Deployment boundary

- Default bind address is `127.0.0.1`; production use binds to the LAN NIC.
- The control interface must never be published to the public internet.
- Secrets live in an out-of-tree config that is never committed.

## 9. Out of scope this round

- Real GPIO / driver board integration (Raspbot I2C address and pins to be verified on the car)
- Camera frame encoding and transport
- Persistent session storage
- Dashboard frontend
- Plugin dynamic discovery and third-party packaging
