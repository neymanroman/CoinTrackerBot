from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from app.constants import MONTH_NAMES_RU


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def local_now(tz_name: str) -> datetime:
    return datetime.now(ZoneInfo(tz_name))


def month_label(year: int, month: int) -> str:
    return f"{MONTH_NAMES_RU[month - 1]} {year}"


def current_year(tz_name: str) -> int:
    return local_now(tz_name).year


def current_year_month(tz_name: str) -> tuple[int, int]:
    now = local_now(tz_name)
    return now.year, now.month


def month_bounds_utc(year: int, month: int, tz_name: str) -> tuple[str, str]:
    tz = ZoneInfo(tz_name)
    start_local = datetime(year, month, 1, tzinfo=tz)
    if month == 12:
        end_local = datetime(year + 1, 1, 1, tzinfo=tz)
    else:
        end_local = datetime(year, month + 1, 1, tzinfo=tz)
    start_utc = start_local.astimezone(timezone.utc).isoformat(timespec="seconds")
    end_utc = end_local.astimezone(timezone.utc).isoformat(timespec="seconds")
    return start_utc, end_utc


def year_bounds_utc(year: int, tz_name: str) -> tuple[str, str]:
    tz = ZoneInfo(tz_name)
    start_local = datetime(year, 1, 1, tzinfo=tz)
    end_local = datetime(year + 1, 1, 1, tzinfo=tz)
    start_utc = start_local.astimezone(timezone.utc).isoformat(timespec="seconds")
    end_utc = end_local.astimezone(timezone.utc).isoformat(timespec="seconds")
    return start_utc, end_utc


def parse_ym(ym: str) -> tuple[int, int] | None:
    if len(ym) != 7 or ym[4] != "-":
        return None
    year_part, month_part = ym.split("-", maxsplit=1)
    if not (year_part.isdigit() and month_part.isdigit()):
        return None
    year = int(year_part)
    month = int(month_part)
    if month < 1 or month > 12:
        return None
    return year, month


def months_current_year_to_date(tz_name: str) -> list[tuple[str, str]]:
    year, month = current_year_month(tz_name)
    result: list[tuple[str, str]] = []
    for current in range(1, month + 1):
        ym = f"{year:04d}-{current:02d}"
        result.append((ym, month_label(year, current)))
    return result
