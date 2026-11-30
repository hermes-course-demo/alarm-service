"""Load demo data: 3 lines, 12 devices, ~50k alarms over the past 7 days.

Run: python -m app.seed [--force]
Without --force it does nothing when devices already exist.
"""

import argparse
import random
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, insert, select, text
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Alarm, Device

LINES = ("A", "B", "C")
DEVICE_TYPES = ("CNC", "Robot", "Conveyor", "Press")
ALARM_CODES = {
    "critical": [("E900", "Emergency stop triggered"), ("E901", "Spindle overheat")],
    "major": [("E500", "Servo position error"), ("E501", "Coolant pressure low")],
    "minor": [("W200", "Tool wear above threshold"), ("W201", "Cycle time drift")],
    "info": [("I100", "Maintenance window reminder"), ("I101", "Recipe changed")],
}
SEVERITY_WEIGHTS = {"critical": 5, "major": 15, "minor": 30, "info": 50}
DEFAULT_ALARM_COUNT = 50_000
DAYS = 7


def build_devices() -> list[dict[str, object]]:
    devices: list[dict[str, object]] = []
    for line in LINES:
        for index, device_type in enumerate(DEVICE_TYPES, start=1):
            devices.append(
                {
                    "name": f"{line}-{device_type}-{index:02d}",
                    "line": f"Line {line}",
                    "type": device_type,
                    "status": "running",
                }
            )
    devices[5]["status"] = "idle"
    devices[10]["status"] = "down"
    return devices


def random_alarm(rng: random.Random, device_ids: list[int], now: datetime) -> dict[str, object]:
    severity = rng.choices(list(SEVERITY_WEIGHTS), weights=list(SEVERITY_WEIGHTS.values()))[0]
    code, message = rng.choice(ALARM_CODES[severity])
    created_at = now - timedelta(seconds=rng.uniform(0, DAYS * 24 * 3600))
    acknowledged = rng.random() < 0.7 and created_at < now - timedelta(hours=1)
    return {
        "device_id": rng.choice(device_ids),
        "severity": severity,
        "code": code,
        "message": message,
        "created_at": created_at,
        "acknowledged_at": created_at + timedelta(minutes=rng.randint(1, 60))
        if acknowledged
        else None,
    }


def seed(session: Session, alarm_count: int = DEFAULT_ALARM_COUNT, force: bool = False) -> bool:
    if not force and session.scalar(select(func.count(Device.id))):
        return False
    session.execute(text("TRUNCATE alarms, devices RESTART IDENTITY CASCADE"))
    session.execute(insert(Device), build_devices())
    device_ids = list(session.scalars(select(Device.id).order_by(Device.id)))
    rng = random.Random(42)
    now = datetime.now(UTC)
    batch: list[dict[str, object]] = []
    for _ in range(alarm_count):
        batch.append(random_alarm(rng, device_ids, now))
        if len(batch) == 5_000:
            session.execute(insert(Alarm), batch)
            batch = []
    if batch:
        session.execute(insert(Alarm), batch)
    session.commit()
    session.execute(text("ANALYZE alarms"))
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="wipe and reseed")
    parser.add_argument("--alarms", type=int, default=DEFAULT_ALARM_COUNT)
    args = parser.parse_args()
    with SessionLocal() as session:
        created = seed(session, alarm_count=args.alarms, force=args.force)
    print("seeded" if created else "already seeded, skipping (use --force to reseed)")


if __name__ == "__main__":
    main()
