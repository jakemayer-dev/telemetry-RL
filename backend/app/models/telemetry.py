from datetime import datetime, timezone
from enum import Enum
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator


def normalize_satellite_id(satellite_id: str) -> str:
    # IDs are case/whitespace-insensitive: " sat-1 " and "SAT-1" are the same satellite.
    return satellite_id.strip().upper()


class HealthStatus(str, Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    CRITICAL = "critical"


class TelemetryCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        populate_by_name=True,  # DB rows are snake_case, API JSON is camelCase
    )

    satellite_id: str = Field(alias="satelliteId", min_length=1)
    timestamp: AwareDatetime  # naive datetimes are rejected
    altitude: float = Field(gt=0)
    velocity: float = Field(gt=0)
    health_status: HealthStatus = Field(alias="healthStatus")

    @field_validator("satellite_id")
    @classmethod
    def _normalize_satellite_id(cls, v: str) -> str:
        return normalize_satellite_id(v)

    @field_validator("timestamp")
    @classmethod
    def _to_utc(cls, v: datetime) -> datetime:
        # Normalize to UTC so ORDER BY on the stored ISO string is chronological.
        return v.astimezone(timezone.utc)


class Telemetry(TelemetryCreate):
    id: UUID