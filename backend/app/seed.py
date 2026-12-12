"""Fill the database with sample telemetry.

Run from the backend folder:  python -m app.seed
Does nothing if the database already has entries.
"""

from datetime import datetime, timedelta, timezone

from app.db import DB_PATH, get_repo
from app.models.telemetry import HealthStatus, TelemetryCreate

# (satellite, hours ago, altitude m, velocity m/s, status)
SAMPLES = [
    ("SAT-001", 1, 408_200, 7_660, HealthStatus.HEALTHY),
    ("SAT-001", 6, 408_150, 7_661, HealthStatus.HEALTHY),
    ("SAT-001", 12, 407_900, 7_662, HealthStatus.HEALTHY),
    ("SAT-002", 2, 550_300, 7_590, HealthStatus.HEALTHY),
    ("SAT-002", 8, 549_800, 7_591, HealthStatus.DEGRADED),
    ("SAT-002", 14, 549_100, 7_593, HealthStatus.DEGRADED),
    ("SAT-003", 3, 785_000, 7_450, HealthStatus.HEALTHY),
    ("SAT-003", 10, 784_600, 7_452, HealthStatus.HEALTHY),
    ("SAT-004", 1, 352_400, 7_700, HealthStatus.CRITICAL),
    ("SAT-004", 5, 358_900, 7_696, HealthStatus.DEGRADED),
    ("SAT-004", 11, 365_200, 7_692, HealthStatus.HEALTHY),
    ("SAT-005", 4, 1_200_000, 7_250, HealthStatus.HEALTHY),
    ("SAT-005", 16, 1_199_500, 7_251, HealthStatus.CRITICAL),
]


def main() -> None:
    repo = get_repo()
    if repo.count_telemetry_data() > 0:
        print(f"{DB_PATH} already has data, skipping")
        return

    now = datetime.now(timezone.utc).replace(microsecond=0)
    for satellite_id, hours_ago, altitude, velocity, status in SAMPLES:
        repo.insert_telemetry_data(
            TelemetryCreate(
                satellite_id=satellite_id,
                timestamp=now - timedelta(hours=hours_ago),
                altitude=altitude,
                velocity=velocity,
                health_status=status,
            )
        )
    print(f"Added {len(SAMPLES)} entries to {DB_PATH}")


if __name__ == "__main__":
    main()
