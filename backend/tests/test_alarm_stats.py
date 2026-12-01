from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.models import Alarm, Device


def test_alarm_stats_counts_by_severity(
    client: TestClient,
    make_device: Callable[..., Device],
    make_alarm: Callable[..., Alarm],
) -> None:
    device = make_device()
    other = make_device("B-CNC-01")
    make_alarm(device, severity="critical")
    make_alarm(device, severity="critical")
    make_alarm(device, severity="info")
    make_alarm(other, severity="major")

    response = client.get(f"/api/devices/{device.id}/alarm-stats")

    assert response.status_code == 200
    body = response.json()
    assert body["device_id"] == device.id
    assert body["window_hours"] == 24
    assert body["total"] == 3
    assert body["by_severity"] == {"critical": 2, "major": 0, "minor": 0, "info": 1}


def test_alarm_stats_excludes_alarms_outside_window(
    client: TestClient,
    make_device: Callable[..., Device],
    make_alarm: Callable[..., Alarm],
) -> None:
    device = make_device()
    make_alarm(device, created_at=datetime.now(UTC) - timedelta(hours=30))

    body = client.get(f"/api/devices/{device.id}/alarm-stats", params={"hours": 24}).json()

    assert body["total"] == 0


def test_alarm_stats_hourly_has_one_point_per_hour(
    client: TestClient, make_device: Callable[..., Device]
) -> None:
    device = make_device()

    body = client.get(f"/api/devices/{device.id}/alarm-stats", params={"hours": 6}).json()

    assert len(body["hourly"]) == 6


def test_alarm_stats_unknown_device(client: TestClient) -> None:
    response = client.get("/api/devices/999/alarm-stats")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "DEVICE_NOT_FOUND"
