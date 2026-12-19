# Contributing to PiRelay

Thanks for helping build an open robotics control framework.

## Development setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

Run the checks locally:

```powershell
pytest -q
ruff check pirelay sdk tests
mypy pirelay
```

## Branch and commit

- Branch off `main`; keep commits small and traceable.
- Commit message describes the change, not the tooling used.
- Do not commit secrets, personal paths or machine-specific configuration.

## Pull request checklist

- [ ] Tests cover the changed behavior (unit, integration or security as fit).
- [ ] Ruff and mypy pass.
- [ ] Documentation updated for any public API change.
- [ ] Status labels in docs are honest: 已实现 / 设计中 / 计划中.
- [ ] No real-hardware claim is made from a mock-only test run.

## Code conventions

- Public interfaces live under `pirelay/hardware/base.py`; drivers implement
  those interfaces.
- Business logic must not import a concrete driver directly.
- New command types are added to the enum, validation and dispatch path
  together.
- Security checks are added next to the feature, not after it.
