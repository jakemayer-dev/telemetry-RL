import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID, uuid4

from app.models.telemetry import HealthStatus, TelemetryCreate, normalize_satellite_id

DATA_COLUMNS = ("satellite_id", "timestamp", "altitude", "velocity", "health_status")
SELECT = f"SELECT id, {', '.join(DATA_COLUMNS)} FROM telemetry"
# id breaks ties so pages stay stable when entries share a timestamp
NEWEST_FIRST = "ORDER BY timestamp DESC, id"


class TelemetryRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.create_table()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        # `with conn` only commits/rolls back; it doesn't close, so close explicitly.
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    @staticmethod
    def _values(telemetry: TelemetryCreate) -> tuple:
        return (
            telemetry.satellite_id,
            telemetry.timestamp.isoformat(),
            telemetry.altitude,
            telemetry.velocity,
            telemetry.health_status.value,
        )

    def _fetch_all(self, sql: str, params: tuple = ()) -> list[dict]:
        with self._connect() as conn:
            return [dict(row) for row in conn.execute(sql, params).fetchall()]

    def create_table(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS telemetry (
                    id            TEXT PRIMARY KEY,   -- UUID4
                    satellite_id  TEXT NOT NULL,
                    timestamp     TEXT NOT NULL,      -- ISO 8601, UTC
                    altitude      REAL NOT NULL,
                    velocity      REAL NOT NULL,
                    health_status TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_telemetry_satellite_id ON telemetry (satellite_id)"
            )

    @staticmethod
    def _filters(satellite_id: str | None, health_status: HealthStatus | None) -> tuple[str, list]:
        clauses: list[str] = []
        params: list = []
        if satellite_id:
            clauses.append("satellite_id = ?")
            params.append(normalize_satellite_id(satellite_id))
        if health_status:
            clauses.append("health_status = ?")
            params.append(HealthStatus(health_status).value)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return where, params

    def get_telemetry_data(
        self,
        satellite_id: str | None = None,
        health_status: HealthStatus | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[dict]:
        where, params = self._filters(satellite_id, health_status)
        sql = f"{SELECT} {where} {NEWEST_FIRST}"
        if limit is not None or offset:
            # SQLite needs a LIMIT before OFFSET; -1 means no limit.
            sql += " LIMIT ? OFFSET ?"
            params += [limit if limit is not None else -1, offset]
        return self._fetch_all(sql, tuple(params))

    def count_telemetry_data(
        self,
        satellite_id: str | None = None,
        health_status: HealthStatus | None = None,
    ) -> int:
        where, params = self._filters(satellite_id, health_status)
        with self._connect() as conn:
            return conn.execute(f"SELECT COUNT(*) FROM telemetry {where}", params).fetchone()[0]

    def get_telemetry_data_by_satellite_id(self, satellite_id: str) -> list[dict]:
        return self._fetch_all(
            f"{SELECT} WHERE satellite_id = ? {NEWEST_FIRST}",
            (normalize_satellite_id(satellite_id),),
        )

    def get_telemetry_data_by_health_status(self, health_status: HealthStatus) -> list[dict]:
        return self._fetch_all(
            f"{SELECT} WHERE health_status = ? {NEWEST_FIRST}",
            (HealthStatus(health_status).value,),
        )

    def get_telemetry_data_by_id(self, telemetry_id: UUID) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(f"{SELECT} WHERE id = ?", (str(telemetry_id),)).fetchone()
        return dict(row) if row else None

    def insert_telemetry_data(self, telemetry: TelemetryCreate) -> dict:
        telemetry_id = uuid4()
        with self._connect() as conn:
            conn.execute(
                f"INSERT INTO telemetry (id, {', '.join(DATA_COLUMNS)}) VALUES (?, ?, ?, ?, ?, ?)",
                (str(telemetry_id), *self._values(telemetry)),
            )
        return self.get_telemetry_data_by_id(telemetry_id)

    def update_telemetry_data(self, telemetry_id: UUID, telemetry: TelemetryCreate) -> dict | None:
        with self._connect() as conn:
            cursor = conn.execute(
                f"UPDATE telemetry SET {', '.join(f'{c} = ?' for c in DATA_COLUMNS)} WHERE id = ?",
                (*self._values(telemetry), str(telemetry_id)),
            )
            if cursor.rowcount == 0:
                return None
        return self.get_telemetry_data_by_id(telemetry_id)

    def delete_telemetry_data(self, telemetry_id: UUID) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM telemetry WHERE id = ?", (str(telemetry_id),))
        return cursor.rowcount > 0
