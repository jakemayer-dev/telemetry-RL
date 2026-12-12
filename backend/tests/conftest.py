import pytest
from fastapi.testclient import TestClient

from app.db import get_repo
from app.main import app
from app.repositories.telemetry import TelemetryRepository


@pytest.fixture
def client(tmp_path):
    # Each test gets its own SQLite file, so tests can't affect each other or the real database.
    repo = TelemetryRepository(str(tmp_path / "test.db"))
    app.dependency_overrides[get_repo] = lambda: repo
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def payload():
    return {
        "satelliteId": "SAT-1",
        "timestamp": "2026-12-11T10:00:00Z",
        "altitude": 408000,
        "velocity": 7660,
        "healthStatus": "healthy",
    }


@pytest.fixture
def create(client, payload):
    """Post an entry, overriding any payload fields, and return the created JSON."""

    def _create(**overrides):
        response = client.post("/telemetry", json={**payload, **overrides})
        assert response.status_code == 201, response.text
        return response.json()

    return _create
