from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import get_session
from app.schemas import TimelinePoint

router = APIRouter(prefix="/api/alarms", tags=["alarms"])

SessionDep = Annotated[Session, Depends(get_session)]

TIMELINE_SQL = text(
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
        ON a.created_at >= b.hour AND a.created_at < b.hour + interval '1 hour'
    GROUP BY b.hour
    ORDER BY b.hour
    """
)


@router.get("/timeline", response_model=list[TimelinePoint])
def alarm_timeline(
    session: SessionDep,
    hours: Annotated[int, Query(ge=1, le=168)] = 24,
) -> list[TimelinePoint]:
    rows = session.execute(TIMELINE_SQL, {"hours": hours}).all()
    return [TimelinePoint(hour=row.hour, count=row.count) for row in rows]
