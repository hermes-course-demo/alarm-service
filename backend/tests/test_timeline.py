from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.models import Alarm, Device


def test_timeline_has_one_point_per_hour(client: TestClient) -> None:
    response = client.get("/api/alarms/timeline", params={"hours": 6})

    assert response.status_code == 200
    points = response.json()
    assert len(points) == 6
    assert all(p["count"] == 0 for p in points)


def test_timeline_counts_recent_alarm(
    client: TestClient,
    make_device: Callable[..., Device],
    make_alarm: Callable[..., Alarm],
) -> None:
    device = make_device()
    make_alarm(device, created_at=datetime.now(UTC) - timedelta(minutes=15))

    points = client.get("/api/alarms/timeline", params={"hours": 3}).json()

    assert points[-1]["count"] == 1


def test_timeline_rejects_out_of_range_hours(client: TestClient) -> None:
    response = client.get("/api/alarms/timeline", params={"hours": 0})

    assert response.status_code == 422
