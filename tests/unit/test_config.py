"""Settings loading tests."""

from pathlib import Path

from pirelay.config.settings import load_settings


def test_defaults() -> None:
    settings = load_settings()
    assert settings.host == "127.0.0.1"
    assert settings.port == 8900
    assert settings.lan_only is True


def test_yaml_override(tmp_path: Path) -> None:
    cfg = tmp_path / "config.yaml"
    cfg.write_text("port: 9123\nmax_speed: 0.5\n", encoding="utf-8")
    settings = load_settings(cfg)
    assert settings.port == 9123
    assert settings.max_speed == 0.5
