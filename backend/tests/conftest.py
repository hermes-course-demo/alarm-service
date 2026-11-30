import os

# Tests always run against a dedicated database; never the dev database.
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://alarm:alarm@localhost:5432/alarm_test"
)

from collections.abc import Callable, Iterator
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import SessionLocal, engine
from app.main import app
from app.models import Alarm, Base, Device


@pytest.fixture(scope="session", autouse=True)
def _schema() -> Iterator[None]:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture()
def session() -> Iterator[Session]:
    with SessionLocal() as db:
        db.execute(text("TRUNCATE alarms, devices RESTART IDENTITY CASCADE"))
        db.commit()
        yield db


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def make_device(session: Session) -> Callable[..., Device]:
    def _make(name: str = "A-CNC-01", status: str = "running") -> Device:
        device = Device(name=name, line="Line A", type="CNC", status=status)
        session.add(device)
        session.commit()
        return device

    return _make


@pytest.fixture()
def make_alarm(session: Session) -> Callable[..., Alarm]:
    def _make(
        device: Device,
        severity: str = "major",
        created_at: datetime | None = None,
        code: str = "E500",
    ) -> Alarm:
        alarm = Alarm(
            device_id=device.id,
            severity=severity,
            code=code,
            message="test alarm",
            created_at=created_at or datetime.now(UTC),
        )
        session.add(alarm)
        session.commit()
        return alarm

    return _make
