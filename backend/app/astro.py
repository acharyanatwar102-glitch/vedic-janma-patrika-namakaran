"""Astronomical engine: Swiss Ephemeris, sidereal zodiac, Lahiri (Chitra Paksha) ayanamsa.

All planetary longitudes are SIDEREAL (swe.FLG_SIDEREAL + SIDM_LAHIRI). Houses use whole-sign
from the sidereal ascendant. Without Swiss Ephemeris data files, pyswisseph falls back to the
built-in Moshier ephemeris (accuracy ~1 arc-second for planets; ample for Panchang purposes).
"""
from datetime import datetime, timedelta, timezone
from math import floor
from zoneinfo import ZoneInfo

import swisseph as swe

from .data import labels as L
from .data import nakshatra_data as nd
from .timeutil import local_to_utc, resolve_timezone

UTC = timezone.utc
swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
def _pick_flags():
    """Prefer Swiss Ephemeris files; fall back to the built-in Moshier ephemeris if files are missing."""
    for base in (swe.FLG_SWIEPH, swe.FLG_MOSEPH):
        try:
            swe.calc_ut(2451545.0, swe.MOON, base | swe.FLG_SIDEREAL | swe.FLG_SPEED)
            return base | swe.FLG_SIDEREAL | swe.FLG_SPEED
        except Exception:
            continue
    return swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED


FLAGS = _pick_flags()
BODIES = {"sun": swe.SUN, "moon": swe.MOON, "mars": swe.MARS, "mercury": swe.MERCURY,
          "jupiter": swe.JUPITER, "venus": swe.VENUS, "saturn": swe.SATURN, "rahu": swe.MEAN_NODE}


def jd_from_dt(dt: datetime) -> float:
    dt = dt.astimezone(UTC)
    return swe.julday(dt.year, dt.month, dt.day, dt.hour + dt.minute / 60 + (dt.second + dt.microsecond / 1e6) / 3600)


def dt_from_jd(jd: float) -> datetime:
    y, m, d, h = swe.revjul(jd)
    base = datetime(y, m, d, tzinfo=UTC)
    return base + timedelta(seconds=round(h * 3600))


def body_lon(jd: float, key: str):
    """Sidereal longitude, speed (deg/day)."""
    if key == "ketu":
        lon, spd = body_lon(jd, "rahu")
        return (lon + 180.0) % 360.0, spd
    xx, _ = swe.calc_ut(jd, BODIES[key], FLAGS)
    return xx[0] % 360.0, xx[3]


def elongation(jd): return (body_lon(jd, "moon")[0] - body_lon(jd, "sun")[0]) % 360.0
def tithi_idx(jd): return int(floor(elongation(jd) / 12.0))                       # 0..29
def karana_idx(jd): return int(floor(elongation(jd) / 6.0))                       # 0..59
def yoga_idx(jd): return int(floor(((body_lon(jd, "sun")[0] + body_lon(jd, "moon")[0]) % 360.0) / (360.0 / 27)))
def nak_idx(jd): return int(floor(round(body_lon(jd, "moon")[0] * 60, 6) / nd.ARCMIN_PER_NAK))


def _edge(fn, jd, direction, max_days=3.0):
    """Time (JD) at which integer function fn changes value, searching from jd in `direction`."""
    base, step = fn(jd), direction / 48.0
    same, t = jd, jd
    for _ in range(int(max_days * 48)):
        t += step
        if fn(t) != base:
            lo, hi = same, t
            for _ in range(45):
                mid = (lo + hi) / 2
                if fn(mid) == base: lo = mid
                else: hi = mid
            return (lo + hi) / 2
        same = t
    return None


def _span(fn, jd):
    s, e = _edge(fn, jd, -1), _edge(fn, jd, +1)
    return s, e


def _rise_set(jd_from, lon, lat, body, rise=True):
    flag = swe.CALC_RISE if rise else swe.CALC_SET
    try:
        res, tret = swe.rise_trans(jd_from, body, flag, (lon, lat, 0.0), 1013.25, 15.0)
    except Exception:
        return None
    return tret[0] if res == 0 else None


def _new_moon_before(jd):
    def f(t): return ((elongation(t) + 180.0) % 360.0) - 180.0
    t0 = jd - elongation(jd) / 12.19
    lo, hi = t0 - 3.0, t0 + 3.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid) < 0: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def _fmt(jd, tz):
    return None if jd is None else dt_from_jd(jd).astimezone(tz).isoformat(timespec="seconds")


def _planet_row(key, abbr, sa, en, lon, spd, asc_rashi):
    n, p, r = nd.locate(lon)
    ri = nd.rashi_info(r)
    return {"key": key, "abbr": abbr, "name_sa": sa, "name_en": en, "longitude": round(lon, 6),
            "rashi_number": r, "rashi_sa": ri["sa"], "rashi_en": ri["en"],
            "degree_in_sign": round(lon % 30, 4), "house": ((r - asc_rashi) % 12) + 1,
            "retrograde": spd < 0 or key in ("rahu", "ketu"),
            "nakshatra_en": nd.NAKSHATRAS[n - 1]["en"], "nakshatra_sa": nd.NAKSHATRAS[n - 1]["sa"], "pada": p}


def calculate(date: str, time: str, lat: float, lon: float, timezone_name: str | None = None,
              tradition: str = "north", calendar: str | None = None) -> dict:
    tzname = timezone_name or resolve_timezone(lat, lon)
    if not tzname:
        raise ValueError("Could not determine timezone; please provide an IANA timezone name.")
    naive, aware, utc_dt, warnings = local_to_utc(date, time, tzname)
    tz = ZoneInfo(tzname)
    jd = jd_from_dt(utc_dt)
    calendar = calendar or ("purnimanta" if tradition in ("north",) else "amanta")

    sun, _ = body_lon(jd, "sun")
    moon, _ = body_lon(jd, "moon")
    ayan = swe.get_ayanamsa_ut(jd)
    _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
    asc = ascmc[0] % 360.0
    asc_n, asc_p, asc_rashi = nd.locate(asc)

    planets = []
    for key, abbr, sa, en in L.PLANETS:
        lg, sp = body_lon(jd, key)
        planets.append(_planet_row(key, abbr, sa, en, lg, sp, asc_rashi))

    # --- Panchang elements at the moment of birth
    el = elongation(jd)
    t_i = tithi_idx(jd); t_num = t_i + 1
    shukla = el < 180.0
    t_sa, t_en = L.tithi(t_num)
    ts, te = _span(tithi_idx, jd)
    y_i = yoga_idx(jd); ys, ye = _span(yoga_idx, jd)
    k_i = karana_idx(jd); k_sa, k_en = L.karana(k_i); ks, ke = _span(karana_idx, jd)
    n_num, pada, moon_rashi = nd.locate(moon)
    ns, ne = _span(nak_idx, jd)
    nak = nd.NAKSHATRAS[n_num - 1]; rec = nd.pada_record(n_num, pada)

    # --- Sunrise / vara (Vedic day begins at local sunrise)
    local_midnight = naive.replace(hour=0, minute=0, second=0).replace(tzinfo=tz)
    jd0 = jd_from_dt(local_midnight)
    sunrise = _rise_set(jd0, lon, lat, swe.SUN, True)
    sunset = _rise_set(jd0, lon, lat, swe.SUN, False)
    moonrise = _rise_set(jd0, lon, lat, swe.MOON, True)
    moonset = _rise_set(jd0, lon, lat, swe.MOON, False)
    vedic_date = naive.date()
    before_sunrise = sunrise is not None and jd < sunrise
    if before_sunrise:
        vedic_date = vedic_date - timedelta(days=1)
    elif sunrise is None:
        warnings.append("No sunrise at this latitude/date; civil date used for Vara.")
    wd = (vedic_date.weekday() + 1) % 7  # Sunday=0
    vara_sa, vara_en = L.VARA[wd]

    # --- Lunar month (new-moon rule; Adhika/Kshaya masa NOT handled)
    nm = _new_moon_before(jd)
    sun_at_nm, _ = body_lon(nm, "sun")
    amanta_idx = (nd.locate(sun_at_nm)[2] % 12)            # 0 = Chaitra
    month_idx = amanta_idx if (calendar == "amanta" or shukla) else (amanta_idx + 1) % 12
    m_sa, m_en = L.LUNAR_MONTH[month_idx]
    sun_rashi = nd.locate(sun)[2]
    sri = nd.rashi_info(sun_rashi)

    chart_style = "south" if tradition == "south" else "north"
    if tradition == "east":
        warnings.append("East Indian chart layout is not implemented; the North Indian layout is shown.")

    return {
        "input": {"local": naive.isoformat(), "utc": utc_dt.isoformat(), "timezone": tzname,
                  "utc_offset": str(aware.utcoffset()), "latitude": lat, "longitude": lon,
                  "tradition": tradition, "calendar": calendar, "warnings": warnings},
        "ayanamsa": {"name": "Lahiri (Chitra Paksha)", "value_deg": round(ayan, 6)},
        "panchang": {
            "vara": {"sa": vara_sa, "en": vara_en, "index": wd, "vedic_date": vedic_date.isoformat(),
                     "before_sunrise": before_sunrise},
            "tithi": {"number": t_num, "sa": t_sa, "en": t_en, "paksha_sa": "शुक्ल" if shukla else "कृष्ण",
                      "paksha_en": "Shukla" if shukla else "Krishna", "start": _fmt(ts, tz), "end": _fmt(te, tz)},
            "nakshatra": {"number": n_num, "sa": nak["sa"], "en": nak["en"], "pada": pada,
                          "start": _fmt(ns, tz), "end": _fmt(ne, tz)},
            "yoga": {"number": y_i + 1, "sa": L.YOGA[y_i][0], "en": L.YOGA[y_i][1], "start": _fmt(ys, tz), "end": _fmt(ye, tz)},
            "karana": {"number": k_i + 1, "sa": k_sa, "en": k_en, "start": _fmt(ks, tz), "end": _fmt(ke, tz)},
            "sunrise": _fmt(sunrise, tz), "sunset": _fmt(sunset, tz),
            "moonrise": _fmt(moonrise, tz), "moonset": _fmt(moonset, tz),
            "lunar_month": {"sa": m_sa, "en": m_en, "convention": calendar},
            "solar": {"rashi_sa": sri["sa"], "rashi_en": sri["en"], "degrees_in_sign": round(sun % 30, 4)},
            "sun_longitude": round(sun, 6), "moon_longitude": round(moon, 6),
        },
        "moon": {"longitude": round(moon, 6), "rashi": nd.rashi_info(moon_rashi), "nakshatra": nak, "pada": pada,
                 "janma_akshara": {"en": rec["syllable_en"], "sa": rec["syllable_sa"]}, "pada_record": rec},
        "lagna": {"longitude": round(asc, 6), "rashi": nd.rashi_info(asc_rashi), "degree_in_sign": round(asc % 30, 4),
                  "nakshatra_en": nd.NAKSHATRAS[asc_n - 1]["en"], "pada": asc_p},
        "planets": planets,
        "traditional": {"gana": nak["gana"], "nadi": nak["nadi"], "yoni": nak["yoni"], "varna": None,
                        "deity_sa": nak["deity_sa"], "deity_en": nak["deity_en"], "nakshatra_ruler": nak["ruler"],
                        "rashi_ruler": nd.rashi_info(moon_rashi)["ruler"], "element": nd.rashi_info(moon_rashi)["element"]},
        "kundli": {"style": chart_style, "asc_rashi": asc_rashi,
                   "houses": [{"house": h, "rashi": ((asc_rashi + h - 2) % 12) + 1} for h in range(1, 13)],
                   "planets": [{"abbr": p["abbr"], "house": p["house"], "rashi": p["rashi_number"],
                                "degree": p["degree_in_sign"], "retrograde": p["retrograde"]} for p in planets]},
    }
