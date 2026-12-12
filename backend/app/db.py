import os
from functools import lru_cache
from pathlib import Path

from app.repositories.telemetry import TelemetryRepository

# Override with TELEMETRY_DB_PATH (tests use a temp file).
DB_PATH = os.environ.get(
    "TELEMETRY_DB_PATH",
    str(Path(__file__).resolve().parent.parent / "telemetry.db"),
)


@lru_cache
def get_repo() -> TelemetryRepository:
    return TelemetryRepository(DB_PATH)
