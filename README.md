# Satellite Telemetry Dashboard

FastAPI + SQLite backend and Angular frontend for viewing, filtering, adding and deleting satellite telemetry.

## Run without Docker

Backend (Python 3.12+), at http://localhost:8000 with API docs at `/docs`:

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend (Node 22.22+), at http://localhost:4200:

```bash
cd frontend
npm install
npm start
```

## Run with Docker

Runs the backend; start the frontend with npm as above.

```bash
docker compose up --build
```

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

## Decisions

- Backend is split into routes (HTTP), a repository (SQL) and Pydantic models (validation).
- SQLite file for storage, so data also survives restarts.
- Entries get UUIDs; a satellite can have many entries.
- Timestamps must include a timezone and are stored in UTC. Timestamps without a timezone are rejected.
- `GET /telemetry` supports `satelliteId`, `status`, `limit` and `offset`, with the total in the `X-Total-Count` header.
- Frontend state lives in a signal-based store; filtering and sorting happen in the browser.
- Health status is `healthy`, `degraded` or `critical`.
- Altitude is in meters, velocity in m/s.