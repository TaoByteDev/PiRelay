# Changelog

All notable changes to PiRelay are documented here. The format follows
Keep a Changelog; versioning follows Semantic Versioning.

## [Unreleased]

### Added

- Yahboom Raspbot HAL adapter: 4WD differential trains, pan/tilt bracket,
  ultrasonic ranger, IR obstacle avoidance, four-channel IR tracker and FPV
  camera; all vendor commands go through a transport contract.
- `robot_backend` setting selects `mock` (default) or `yahboom`; the yahboom
  backend still uses an in-memory transport until the real bus is verified.
- `hardware_unavailable` (503) error when the required bus or device is not
  configured on the host.

### Fixed

- Control lease deadline is now renewed from the most recent heartbeat; the
  `heartbeat_timeout_seconds` setting actually governs expiry.
- Lease expiry triggers a safety stop instead of only dropping the record.
- Servo commands now pass the safety guard; estop blocks both motors and
  servos.
- WebSocket connections apply the same allowlist auth as HTTP; an unauthorized
  client is closed with code 4003.
- A disconnect only releases the lease and stops the robot when the dropping
  client held control; idle clients no longer affect other sessions.
- Empty `allowed_clients` denies every client by default; `"*"` remains an
  explicit open-LAN development opt-in.
- Emergency-stop recovery is admin-only (`admin_clients`), drops the active
  lease, and never restores a queued motion command.
- Camera capture returns a clear 404 with no camera and isolates driver
  failures as a 422 instead of crashing the service.

## [0.1.0] - 2026-12-19

### Added

- Public open-source repository scaffold with GPL-3.0-only license.
- Core domain models, enums and typed error codes.
- YAML settings loader with LAN-only safe defaults.
- Hardware Abstraction Layer interfaces: `Robot`, `Motor`, `Servo`,
  `Sensor`, `Camera`.
- In-memory mock robot and mock devices.
- Control lease manager: request, release, heartbeat, expiry, conflict
  detection.
- Safety manager: independent estop, speed clamp, disconnect stop, authorized
  estop recovery.
- HTTP REST API: health, device list, control lease, command dispatch.
- WebSocket channel: state broadcast and heartbeat.
- Python Agent SDK typed client surface.
- Unit, integration and security test suite.
- Ruff and mypy static checks; GitHub Actions CI workflow.

### Notes

- Hardware drivers are mocks only; no real robot has been verified.
- Dashboard frontend, camera pipeline and plugin dynamic loading are planned.
