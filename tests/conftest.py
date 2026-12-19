"""Shared pytest fixtures for PiRelay tests."""

import pytest
from fastapi.testclient import TestClient
from pirelay.config.settings import Settings
from pirelay.server.runtime import Runtime, build_runtime


@pytest.fixture
def settings() -> Settings:
    return Settings()


@pytest.fixture
def runtime(settings: Settings) -> Runtime:
    return build_runtime(settings)


@pytest.fixture
def client(runtime: Runtime) -> TestClient:
    return TestClient(runtime.app)
