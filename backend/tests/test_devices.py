from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient

from app.models import Alarm, Device


def test_list_devices_returns_status_and_alarm_count(
    client: TestClient,
    make_device: Callable[..., Device],
    make_alarm: Callable[..., Alarm],
) -> None:
    cnc = make_device("A-CNC-01", status="running")
    make_device("A-Press-04", status="down")
    make_alarm(cnc)
    make_alarm(cnc, severity="critical")

    response = client.get("/api/devices")

    assert response.status_code == 200
    body = response.json()
    assert [d["name"] for d in body] == ["A-CNC-01", "A-Press-04"]
    assert body[0]["alarms_today"] == 2
    assert body[1]["status"] == "down"
    assert body[1]["alarms_today"] == 0


def test_alarms_today_excludes_previous_days(
    client: TestClient,
    make_device: Callable[..., Device],
    make_alarm: Callable[..., Alarm],
) -> None:
    device = make_device()
    make_alarm(device, created_at=datetime.now(UTC) - timedelta(days=2))

    response = client.get(f"/api/devices/{device.id}")

    assert response.status_code == 200
    assert response.json()["alarms_today"] == 0


def test_get_device_not_found(client: TestClient) -> None:
    response = client.get("/api/devices/999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "DEVICE_NOT_FOUND"


def test_device_alarms_newest_first_with_limit(
    client: TestClient,
    make_device: Callable[..., Device],
    make_alarm: Callable[..., Alarm],
) -> None:
    device = make_device()
    now = datetime.now(UTC)
    for minutes in (30, 10, 20):
        make_alarm(device, created_at=now - timedelta(minutes=minutes), code=f"E{minutes}")

    response = client.get(f"/api/devices/{device.id}/alarms", params={"limit": 2})

    assert response.status_code == 200
    assert [a["code"] for a in response.json()] == ["E10", "E20"]


def test_device_alarms_filter_by_severity(
    client: TestClient,
    make_device: Callable[..., Device],
    make_alarm: Callable[..., Alarm],
) -> None:
    device = make_device()
    make_alarm(device, severity="critical")
    make_alarm(device, severity="info")

    response = client.get(f"/api/devices/{device.id}/alarms", params={"severity": "critical"})

    assert [a["severity"] for a in response.json()] == ["critical"]


def test_device_alarms_rejects_unknown_severity(
    client: TestClient, make_device: Callable[..., Device]
) -> None:
    device = make_device()

    response = client.get(f"/api/devices/{device.id}/alarms", params={"severity": "fatal"})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_device_alarms_unknown_device(client: TestClient) -> None:
    response = client.get("/api/devices/999/alarms")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "DEVICE_NOT_FOUND"
