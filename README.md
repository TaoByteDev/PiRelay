# PiRelay

**One Protocol. Many Robots.**

An open-source LAN robotics control framework for AI Agents and humans.
A computer-side Agent connects to a Raspberry Pi (or other robot) over the
local network, drives motors, servos and sensors through one unified API,
while a browser panel lets a human take over without any AI involved.

一个面向 AI Agent 的开源机器人局域网控制与通信框架。电脑端 Agent 通过局域网连接
树莓派等机器人，用统一 API 控制电机、舵机和传感器；浏览器遥控界面让普通人
不依赖 AI 也能操作机器人。

> **Project status / 项目状态:** `0.1.0` — scaffold and interfaces only.
> Hardware is an in-memory **mock**; no real robot has been verified with this
> code yet. Features below are marked 已实现 / 设计中 / 计划中.

## Features / 功能

| Area | Status | Notes |
| --- | --- | --- |
| Agent SDK (Python, async) | 已实现 | Typed client surface; reconnect and motion helpers planned |
| Human control panel | 计划中 | Browser UI lives under `dashboard/` |
| HTTP REST API | 已实现 | Health, devices, control lease, command dispatch |
| Real-time WebSocket | 已实现 | State broadcast and heartbeat channel |
| Dual control mode (Manual / Agent) | 已实现 | One motion controller at a time, lease + heartbeat |
| Control Manager (request / release / lease / conflict) | 已实现 | Lease expires without heartbeat |
| Safety Manager (estop, speed limit, disconnect stop, lockout) | 已实现 | Estop recovery requires explicit authorization |
| Hardware Abstraction Layer | 已实现 | Interfaces + mock drivers; Raspbot adapter scaffold on an in-memory transport; real GPIO drivers are not guessed |
| Plugin system | 设计中 | Registry and capability declaration defined; dynamic loading planned |
| Camera plugin | 计划中 | Capture interface declared; frame transport planned |
| Third-party hardware drivers | 计划中 | Per-kind driver packages behind the HAL |

## Architecture / 架构

```
┌──────────────────────── Computer ────────────────────────┐
│  PiRelay Client                                          │
│  ┌──────────────┐  ┌──────────────────┐  ┌─────────────┐ │
│  │ Agent SDK    │  │ Control Panel    │  │ Connection  │ │
│  │ (Python API) │  │ (browser, plan) │  │ Manager     │ │
│  └──────────────┘  └──────────────────┘  └─────────────┘ │
└───────────────────────────┬─────────────────────────────┘
                            │ LAN: HTTP + WebSocket
┌───────────────────────────┴─────────────────────────────┐
│  PiRelay Core (on the robot)                            │
│  API Server · WS Manager · Control Manager · Safety      │
│  HAL · Plugin Manager · Device Manager · Logging         │
└─────────────────────────────────────────────────────────┘
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for module responsibilities,
request flow and safety chain.

## Tech Stack / 技术栈

- Python 3.12+, FastAPI, Pydantic v2, asyncio
- HTTP REST + WebSocket, YAML configuration
- pytest + pytest-asyncio, Ruff, mypy
- Frontend (planned): HTML / CSS / TypeScript

## Quick Start / 快速开始

```powershell
# From the repository root
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
uvicorn pirelay.asgi:app --host 127.0.0.1 --port 8900
```

Open <http://127.0.0.1:8900/health> to confirm the service is up.
Devices, control lease and command endpoints are documented in
[`docs/API_SPEC.md`](docs/API_SPEC.md).

## Layout / 目录

```
pirelay/
  core/        # Domain models, enums, errors
  config/      # YAML settings
  logging/     # Logging helpers
  hardware/    # HAL interfaces + mocks + vendor adapters (motors, servos, sensors, cameras)
  devices/     # Device registry
  control/     # Control lease manager
  safety/      # Safety manager
  communication/ # Protocol envelopes
  plugins/     # Plugin registry
  api/         # HTTP routes and WebSocket
  server/      # Composition root
sdk/python/    # Agent Python SDK
dashboard/     # Human panel (planned)
protocol/      # Wire protocol overview
docs/          # Architecture, API spec, roadmap, guides
tests/         # unit / integration / security / mocks
```

## Roadmap / 路线图

See [`docs/ROADMAP.md`](docs/ROADMAP.md). Sorted by phase, with each item
marked 已实现 / 设计中 / 计划中.

## Contributing / 贡献

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before opening a pull request.
All communication follows [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

## Security / 安全

PiRelay targets a LAN-only deployment. The control interface must never be
exposed to the public internet, and the framework provides no arbitrary shell
or raw GPIO write endpoint. Read [`SECURITY.md`](SECURITY.md).

## License / 许可证

GPL-3.0-only — see [`LICENSE`](LICENSE).
