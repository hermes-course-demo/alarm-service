from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import Label

from app.db import get_session
from app.errors import device_not_found
from app.models import Alarm, Device
from app.schemas import (
    AlarmOut,
    AlarmStats,
    DeviceOut,
    HourlyCount,
    Severity,
    SeverityCounts,
)

router = APIRouter(prefix="/api/devices", tags=["devices"])

SessionDep = Annotated[Session, Depends(get_session)]

HOURLY_SQL = text(
    """
    WITH buckets AS (
        SELECT generate_series(
            date_trunc('hour', now()) - make_interval(hours => :hours - 1),
            date_trunc('hour', now()),
            interval '1 hour'
        ) AS hour
    )
    SELECT b.hour AS hour, count(a.id) AS count
    FROM buckets b
    LEFT JOIN alarms a
        ON a.device_id = :device_id
        AND a.created_at >= b.hour AND a.created_at < b.hour + interval '1 hour'
    GROUP BY b.hour
    ORDER BY b.hour
    """
)


def _alarms_today_column() -> Label[int]:
    start_of_day = func.date_trunc("day", func.now())
    end_of_day = start_of_day + func.make_interval(0, 0, 0, 1)
    return (
        select(func.count(Alarm.id))
        .where(
            Alarm.device_id == Device.id,
            Alarm.created_at >= start_of_day,
            Alarm.created_at < end_of_day,
        )
        .correlate(Device)
        .scalar_subquery()
        .label("alarms_today")
    )


def _to_out(device: Device, alarms_today: int) -> DeviceOut:
    return DeviceOut(
        id=device.id,
        name=device.name,
        line=device.line,
        type=device.type,
        status=device.status,
        alarms_today=alarms_today,
    )


@router.get("", response_model=list[DeviceOut])
def list_devices(session: SessionDep) -> list[DeviceOut]:
    rows = session.execute(select(Device, _alarms_today_column()).order_by(Device.id)).all()
    return [_to_out(device, count) for device, count in rows]


@router.get("/{device_id}", response_model=DeviceOut)
def get_device(device_id: int, session: SessionDep) -> DeviceOut:
    row = session.execute(
        select(Device, _alarms_today_column()).where(Device.id == device_id)
    ).first()
    if row is None:
        raise device_not_found(device_id)
    device, count = row
    return _to_out(device, count)


@router.get("/{device_id}/alarms", response_model=list[AlarmOut])
def list_device_alarms(
    device_id: int,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
    severity: Severity | None = None,
) -> list[Alarm]:
    if session.get(Device, device_id) is None:
        raise device_not_found(device_id)
    query = select(Alarm).where(Alarm.device_id == device_id)
    if severity is not None:
        query = query.where(Alarm.severity == severity)
    query = query.order_by(Alarm.created_at.desc(), Alarm.id.desc()).limit(limit)
    return list(session.scalars(query))


@router.get("/{device_id}/alarm-stats", response_model=AlarmStats)
def device_alarm_stats(
    device_id: int,
    session: SessionDep,
    hours: Annotated[int, Query(ge=1, le=168)] = 24,
) -> AlarmStats:
    if session.get(Device, device_id) is None:
        raise device_not_found(device_id)
    since = func.now() - func.make_interval(0, 0, 0, 0, hours)
    rows = session.execute(
        select(Alarm.severity, func.count(Alarm.id))
        .where(Alarm.device_id == device_id, Alarm.created_at >= since)
        .group_by(Alarm.severity)
    ).all()
    counts = {severity: count for severity, count in rows}
    hourly = session.execute(HOURLY_SQL, {"hours": hours, "device_id": device_id}).all()
    return AlarmStats(
        device_id=device_id,
        window_hours=hours,
        total=sum(counts.values()),
        by_severity=SeverityCounts(**counts),
        hourly=[HourlyCount(hour=row.hour, count=row.count) for row in hourly],
    )
