## Run with Docker

Runs the backend; start the frontend with npm as above.

```bash
docker compose up --build
```

## Run without Docker

Backend at http://localhost:8000/docs:

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend at http://localhost:4200:

```bash
cd frontend
npm install
npm start
```

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

## Decisions

- Backend is split into routes (HTTP), a repository (SQL) and Pydantic models (validation).
- Satellite IDs are stored all uppercase and whitespace stripped for normalization.
- Numeric values are also whitespace stripped and leading 0 stripped.
- Timestamps must include a timezone and are stored in UTC. Timestamps without a timezone are rejected.
- Redirect to /docs from localhost:8000
- SQLite file for storage, so data also survives restarts.
- Entries get UUIDs as a satellite can have many entries.
- `GET /telemetry` supports `satelliteId`, `status`, `limit` and `offset`, with the total in the `X-Total-Count` header.
- Frontend state lives in a signal-based store; filtering and sorting happen in the browser.
- Health status is `healthy`, `degraded` or `critical`.
- Altitude is in meters, velocity in m/s.