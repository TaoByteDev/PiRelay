# Changelog

All notable changes to PiRelay are documented here. The format follows
Keep a Changelog; versioning follows Semantic Versioning.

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
