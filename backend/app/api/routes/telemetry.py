from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.db import get_repo
from app.models.telemetry import HealthStatus, Telemetry, TelemetryCreate
from app.repositories.telemetry import TelemetryRepository

router = APIRouter(prefix="/telemetry", tags=["telemetry"])

NOT_FOUND = {404: {"description": "Telemetry entry not found"}}
MAX_PAGE_SIZE = 1000
TOTAL_COUNT_HEADER = "X-Total-Count"


def _not_found(telemetry_id: UUID) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Telemetry entry {telemetry_id} not found",
    )


@router.get("", response_model=list[Telemetry])
def list_telemetry(
    response: Response,
    satellite_id: str | None = Query(None, alias="satelliteId", description="Only this satellite"),
    # `status` would shadow fastapi.status, hence the alias.
    health_status: HealthStatus | None = Query(None, alias="status", description="Only this health status"),
    limit: int | None = Query(None, ge=1, le=MAX_PAGE_SIZE, description="Page size; omit for all entries"),
    offset: int = Query(0, ge=0, description="Entries to skip"),
    repo: TelemetryRepository = Depends(get_repo),
):
    # Pagination is opt-in and the body stays a plain list, so clients that don't page
    # are unaffected. The total (after filters) goes in a header for building page controls.
    response.headers[TOTAL_COUNT_HEADER] = str(repo.count_telemetry_data(satellite_id, health_status))
    return repo.get_telemetry_data(satellite_id, health_status, limit, offset)


@router.get("/satellite/{satellite_id}", response_model=list[Telemetry])
def list_telemetry_by_satellite(satellite_id: str, repo: TelemetryRepository = Depends(get_repo)):
    return repo.get_telemetry_data_by_satellite_id(satellite_id)


@router.get("/health/{health_status}", response_model=list[Telemetry])
def list_telemetry_by_health_status(
    health_status: HealthStatus,
    repo: TelemetryRepository = Depends(get_repo),
):
    return repo.get_telemetry_data_by_health_status(health_status)


@router.get("/{telemetry_id}", response_model=Telemetry, responses=NOT_FOUND)
def get_telemetry(telemetry_id: UUID, repo: TelemetryRepository = Depends(get_repo)):
    record = repo.get_telemetry_data_by_id(telemetry_id)
    if record is None:
        raise _not_found(telemetry_id)
    return record


@router.post("", response_model=Telemetry, status_code=status.HTTP_201_CREATED)
def create_telemetry(body: TelemetryCreate, repo: TelemetryRepository = Depends(get_repo)):
    return repo.insert_telemetry_data(body)


@router.put("/{telemetry_id}", response_model=Telemetry, responses=NOT_FOUND)
def update_telemetry(
    telemetry_id: UUID,
    body: TelemetryCreate,
    repo: TelemetryRepository = Depends(get_repo),
):
    record = repo.update_telemetry_data(telemetry_id, body)
    if record is None:
        raise _not_found(telemetry_id)
    return record


@router.delete("/{telemetry_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND)
def delete_telemetry(telemetry_id: UUID, repo: TelemetryRepository = Depends(get_repo)):
    if not repo.delete_telemetry_data(telemetry_id):
        raise _not_found(telemetry_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
