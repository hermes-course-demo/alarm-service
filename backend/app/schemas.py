from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

DeviceStatus = Literal["running", "idle", "down"]
Severity = Literal["critical", "major", "minor", "info"]


class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    line: str
    type: str
    status: DeviceStatus
    alarms_today: int


class AlarmOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: int
    severity: Severity
    code: str
    message: str
    created_at: datetime
    acknowledged_at: datetime | None


class SeverityCounts(BaseModel):
    critical: int = 0
    major: int = 0
    minor: int = 0
    info: int = 0


class HourlyCount(BaseModel):
    hour: datetime
    count: int


class AlarmStats(BaseModel):
    device_id: int
    window_hours: int
    total: int
    by_severity: SeverityCounts
    hourly: list[HourlyCount]


class TimelinePoint(BaseModel):
    hour: datetime
    count: int


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody
