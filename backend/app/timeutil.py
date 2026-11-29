"""Timezone resolution and local -> UTC conversion (historical offsets via IANA tzdata)."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UTC = timezone.utc


def resolve_timezone(lat: float, lon: float) -> str | None:
    try:
        from timezonefinder import TimezoneFinder
        return TimezoneFinder().timezone_at(lat=lat, lng=lon)
    except Exception:
        # Safety net if timezonefinder is unavailable: India only; elsewhere the user must supply a timezone.
        return "Asia/Kolkata" if (6.0 <= lat <= 37.5 and 68.0 <= lon <= 97.5) else None


def parse_local(date_str: str, time_str: str) -> datetime:
    t = time_str.strip()
    fmt = "%H:%M:%S" if t.count(":") == 2 else "%H:%M"
    return datetime.strptime(f"{date_str.strip()} {t}", f"%Y-%m-%d {fmt}")


def local_to_utc(date_str: str, time_str: str, tzname: str):
    """Return (naive_local, aware_local, aware_utc, warnings)."""
    try:
        tz = ZoneInfo(tzname)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        raise ValueError(f"Unknown timezone '{tzname}'")
    naive = parse_local(date_str, time_str)
    warnings = []
    aware = naive.replace(tzinfo=tz)
    back = aware.astimezone(UTC).astimezone(tz).replace(tzinfo=None)
    if back != naive:
        warnings.append("This local time does not exist (daylight-saving gap); the pre-transition offset was used.")
    elif naive.replace(tzinfo=tz, fold=0).utcoffset() != naive.replace(tzinfo=tz, fold=1).utcoffset():
        warnings.append("This local time occurred twice (daylight-saving overlap); the first occurrence was used.")
    return naive, aware, aware.astimezone(UTC), warnings
