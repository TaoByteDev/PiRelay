# Security Policy

## 1. Deployment model

PiRelay is designed for a **local area network**. The default bind address is
`127.0.0.1`; when deployed on a robot, bind to the LAN NIC only. Do not publish
the control interface to the public internet.

## 2. Built-in boundaries

- No arbitrary shell command execution endpoint exists or will be added.
- No raw GPIO write endpoint exists; hardware access goes through the HAL and
  validated command types.
- Unknown clients are refused when an allowlist is configured.
- Motion commands require a control lease; one motion controller at a time.
- Every motion command passes through the Safety Manager before reaching the
  HAL.
- Estop is independent of the lease and cannot be cleared by a normal Agent
  command; recovery requires explicit authorization.
- Dropped connections trigger disconnect stop; leases expire without
  heartbeats.
- Command parameters are validated by schema and numeric range.

## 3. Secrets

- Never commit SSH keys, GitHub tokens, passwords or API tokens.
- Configuration containing secrets lives outside the repository and is
  excluded by `.gitignore`.

## 4. Plugin boundary (design target)

- Plugins declare capabilities explicitly.
- A plugin failure is contained at the plugin boundary.
- Plugin permission profiles are defined in Phase 2.

## 5. Reporting

If you find a security issue, open a private security advisory on GitHub rather
than a public issue. Include the affected version, steps to reproduce and
impact.
