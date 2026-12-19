# Roadmap

Status legend: **已实现** = working code and tests; **设计中** = interface
defined, implementation pending; **计划中** = planned, no design locked yet.

## Phase 0 — Scaffold and interfaces (this round)

- [x] 已实现 Public repository, license, project metadata and CI workflow
- [x] 已实现 Core domain models, enums and error codes
- [x] 已实现 YAML settings loader with LAN-only defaults
- [x] 已实现 HAL interfaces (`Robot`, `Motor`, `Servo`, `Sensor`, `Camera`)
- [x] 已实现 In-memory mock robot and devices
- [x] 已实现 Control lease manager: request, release, heartbeat, expiry, conflict
- [x] 已实现 Safety manager: estop, speed clamp, disconnect stop, authorized recovery
- [x] 已实现 HTTP REST API: health, devices, control, command dispatch
- [x] 已实现 WebSocket state and heartbeat channel
- [x] 已实现 Client allowlist auth on HTTP and WebSocket; admin-only estop recovery
- [x] 已实现 Lease expiry governed by heartbeat timeout, with safety stop on expiry
- [x] 已实现 Estop guard covering motors and servos; recovery drops the lease
- [x] 已实现 Python Agent SDK typed surface
- [x] 已实现 Unit / integration / security test suite
- [x] 已实现 Ruff and mypy static checks in CI

## Phase 1 — Real hardware bridge and panel

- [x] 已实现 Raspbot HAL adapter scaffold: 4WD trains, pan/tilt bracket, ultrasonic,
      IR obstacle avoidance, IR tracker, FPV camera; runs on an in-memory transport
- [ ] 设计中 Real vendor transport: verify driver-board model, I2C address and GPIO
      mapping on the physical car before wiring the bus (pins live in the driver, not core)
- [ ] 设计中 Plugin registry: initialize/teardown lifecycle and error isolation
- [ ] 计划中 Basic browser control panel: drive, status view, estop
- [ ] 设计中 SDK automatic reconnect, lease resync and higher-level motion helpers
- [ ] 计划中 Sensor read-back over HTTP and WebSocket

## Phase 2 — Camera, multi-robot and hardening

- [ ] 计划中 Camera capture pipeline: frame format, transport, throttle
- [ ] 计划中 Multiple robots behind one Core with per-device identity
- [ ] 计划中 Client permission profiles (human / agent / read-only)
- [ ] 计划中 Replay protection and request nonces
- [ ] 计划中 Package releases (wheel, install instructions, versioned protocol)

## Notes

- Mock test passes do **not** count as real-hardware verification.
- No GPIO pin or driver board assumption is baked into the core before a
  target robot is selected.
