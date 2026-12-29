"""IST date/time helpers.

Business dates are IST calendar dates (YYYY-MM-DD). Timestamps are stored as
IST wall-clock datetimes and serialised with an explicit +05:30 offset.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache

from app.core.config import get_settings

IST = timezone(timedelta(hours=5, minutes=30))


def ist_now() -> datetime:
    return datetime.now(IST).replace(tzinfo=None, microsecond=0)


def ist_today() -> date:
    return ist_now().date()


@lru_cache(maxsize=1)
def _configured_as_of() -> date | None:
    return get_settings().as_of_date


def as_of_date() -> date:
    """The reporting date. Demo deployments pin this so results are reproducible."""
    return _configured_as_of() or ist_today()


def iso_ist(dt: datetime | date | None) -> str | None:
    if dt is None:
        return None
    if isinstance(dt, date) and not isinstance(dt, datetime):
        return dt.isoformat()
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=IST)
    else:
        dt = dt.astimezone(IST)
    return dt.replace(microsecond=0).isoformat()


def start_of_day(d: date) -> datetime:
    return datetime.combine(d, time.min)


def month_start(d: date) -> date:
    return d.replace(day=1)


def add_days(d: date, days: int) -> date:
    return d + timedelta(days=days)


def week_start_monday(d: date) -> date:
    return d - timedelta(days=d.weekday())
