import pytest

MISSING_ID = "00000000-0000-0000-0000-000000000000"


def test_create_entry(client, payload):
    response = client.post("/telemetry", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["satelliteId"] == "SAT-1"
    assert body["healthStatus"] == "healthy"


@pytest.mark.parametrize(
    "field, value",
    [
        ("timestamp", "not-a-date"),
        ("timestamp", "2026-12-11T10:00:00"),  # no timezone
        ("altitude", -5),
        ("velocity", 0),
        ("healthStatus", "broken"),
    ],
)
def test_create_rejects_invalid_data(client, payload, field, value):
    response = client.post("/telemetry", json={**payload, field: value})
    assert response.status_code == 422


def test_list_entries(client, create):
    create(timestamp="2026-12-11T08:00:00Z")
    create(timestamp="2026-12-11T10:00:00Z")

    response = client.get("/telemetry")
    assert response.status_code == 200
    assert [e["timestamp"] for e in response.json()] == ["2026-12-11T10:00:00Z", "2026-12-11T08:00:00Z"]


def test_list_filters(client, create):
    create(satelliteId="SAT-1", healthStatus="healthy")
    create(satelliteId="SAT-2", healthStatus="critical")
    create(satelliteId="SAT-2", healthStatus="healthy")

    assert len(client.get("/telemetry", params={"satelliteId": "SAT-2"}).json()) == 2
    assert len(client.get("/telemetry", params={"status": "critical"}).json()) == 1
    assert len(client.get("/telemetry", params={"satelliteId": "SAT-2", "status": "healthy"}).json()) == 1


def test_list_pagination(client, create):
    for hour in range(5):
        create(timestamp=f"2026-12-11T{hour:02d}:00:00Z")

    response = client.get("/telemetry", params={"limit": 2, "offset": 2})
    assert len(response.json()) == 2
    assert response.headers["X-Total-Count"] == "5"


def test_get_entry(client, create):
    entry = create()

    assert client.get(f"/telemetry/{entry['id']}").json() == entry
    assert client.get(f"/telemetry/{MISSING_ID}").status_code == 404


def test_delete_entry(client, create):
    entry = create()

    assert client.delete(f"/telemetry/{entry['id']}").status_code == 204
    assert client.get(f"/telemetry/{entry['id']}").status_code == 404
    assert client.delete(f"/telemetry/{entry['id']}").status_code == 404
