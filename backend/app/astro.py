"""Astronomical engine: Swiss Ephemeris, sidereal zodiac.

Options: ayanamsa (Lahiri default), Rahu node (mean/true), sunrise convention (standard/hindu).
All planetary longitudes are SIDEREAL. Houses are whole-sign from the sidereal ascendant.
Without Swiss Ephemeris data files pyswisseph falls back to the built-in Moshier ephemeris
(about 1 arc-second for planets; a few arc-seconds for the Moon).
"""
import threading
from datetime import datetime, time as dtime, timedelta, timezone
from math import floor
from zoneinfo import ZoneInfo

import swisseph as swe

from . import vedic
from .data import labels as L
from .data import nakshatra_data as nd
from .timeutil import local_to_utc, resolve_timezone

UTC = timezone.utc
_lock = threading.Lock()   # swisseph keeps global state (sidereal mode); serialise calculations


def _pick_flags():
    for base in (swe.FLG_SWIEPH, swe.FLG_MOSEPH):
        try:
            swe.calc_ut(2451545.0, swe.MOON, base | swe.FLG_SIDEREAL | swe.FLG_SPEED)
            return base | swe.FLG_SIDEREAL | swe.FLG_SPEED
        except Exception:
            continue
    return swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED


FLAGS = _pick_flags()
AYANAMSAS = {
    "lahiri": ("Lahiri (Chitra Paksha)", "SIDM_LAHIRI"), "raman": ("B. V. Raman", "SIDM_RAMAN"),
    "krishnamurti": ("Krishnamurti (KP)", "SIDM_KRISHNAMURTI"), "true_chitra": ("True Chitra Paksha", "SIDM_TRUE_CITRA"),
    "yukteshwar": ("Sri Yukteshwar", "SIDM_YUKTESHWAR"), "fagan_bradley": ("Fagan/Bradley", "SIDM_FAGAN_BRADLEY"),
}
BODIES = {"sun": swe.SUN, "moon": swe.MOON, "mars": swe.MARS, "mercury": swe.MERCURY,
          "jupiter": swe.JUPITER, "venus": swe.VENUS, "saturn": swe.SATURN}
_cfg = {"node": swe.MEAN_NODE}


def available_ayanamsas() -> dict:
    return {k: v[0] for k, v in AYANAMSAS.items() if hasattr(swe, v[1])}


def jd_from_dt(dt: datetime) -> float:
    dt = dt.astimezone(UTC)
    return swe.julday(dt.year, dt.month, dt.day, dt.hour + dt.minute / 60 + (dt.second + dt.microsecond / 1e6) / 3600)


def dt_from_jd(jd: float) -> datetime:
    y, m, d, h = swe.revjul(jd)
    return datetime(y, m, d, tzinfo=UTC) + timedelta(seconds=round(h * 3600))


def body_lon(jd: float, key: str):
    """Sidereal longitude, speed (deg/day)."""
    if key == "ketu":
        lon, spd = body_lon(jd, "rahu")
        return (lon + 180.0) % 360.0, spd
    body = _cfg["node"] if key == "rahu" else BODIES[key]
    xx, _ = swe.calc_ut(jd, body, FLAGS)
    return xx[0] % 360.0, xx[3]


def elongation(jd): return (body_lon(jd, "moon")[0] - body_lon(jd, "sun")[0]) % 360.0
def tithi_idx(jd): return int(floor(elongation(jd) / 12.0))
def karana_idx(jd): return int(floor(elongation(jd) / 6.0))
def yoga_idx(jd): return int(floor(((body_lon(jd, "sun")[0] + body_lon(jd, "moon")[0]) % 360.0) / (360.0 / 27)))
def nak_idx(jd): return int(floor(round(body_lon(jd, "moon")[0] * 60, 6) / nd.ARCMIN_PER_NAK))
def pada_idx(jd): return int(floor(round(body_lon(jd, "moon")[0] * 60, 6) / nd.ARCMIN_PER_PADA))


def _asc(jd, lat, lon):
    _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
    return ascmc[0] % 360.0


def _edge(fn, jd, direction, max_days=3.0, per_day=48):
    """JD at which integer function fn changes value, searching from jd in `direction`."""
    base, step = fn(jd), direction / float(per_day)
    same, t = jd, jd
    for _ in range(int(max_days * per_day)):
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


def _span(fn, jd, per_day=48, max_days=3.0):
    return _edge(fn, jd, -1, max_days, per_day), _edge(fn, jd, +1, max_days, per_day)


def _rise_set(jd_from, lon, lat, body, rise=True, hindu=False):
    flag = swe.CALC_RISE if rise else swe.CALC_SET
    try:
        if hindu and body == swe.SUN:   # disc centre on the true horizon, no refraction (traditional panchang convention)
            flag |= getattr(swe, "BIT_HINDU_RISING", swe.BIT_DISC_CENTER | swe.BIT_NO_REFRACTION)
            res, tret = swe.rise_trans(jd_from, body, flag, (lon, lat, 0.0), 0.0, 0.0)
        else:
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
            "nakshatra_en": nd.NAKSHATRAS[n - 1]["en"], "nakshatra_sa": nd.NAKSHATRAS[n - 1]["sa"], "pada": p,
            "dignity": vedic.dignity(en, r), "navamsa_rashi": vedic.navamsa_rashi(lon)}


def calculate(date, time, lat, lon, timezone_name=None, tradition="north", calendar=None,
              ayanamsa="lahiri", node="mean", sunrise_mode="standard", time_exact=True) -> dict:
    with _lock:
        return _calculate(date, time, lat, lon, timezone_name, tradition, calendar, ayanamsa, node, sunrise_mode, time_exact)


def _calculate(date, time, lat, lon, timezone_name, tradition, calendar, ayanamsa, node, sunrise_mode, time_exact):
    amap = available_ayanamsas()
    if ayanamsa not in amap:
        ayanamsa = "lahiri"
    swe.set_sid_mode(getattr(swe, AYANAMSAS[ayanamsa][1]), 0, 0)
    _cfg["node"] = swe.TRUE_NODE if node == "true" else swe.MEAN_NODE
    hindu = sunrise_mode == "hindu"

    tzname = timezone_name or resolve_timezone(lat, lon)
    if not tzname:
        raise ValueError("Could not determine the timezone; please enter an IANA timezone name such as Asia/Kolkata.")
    naive, aware, utc_dt, warnings = local_to_utc(date, time, tzname)
    tz = ZoneInfo(tzname)
    jd = jd_from_dt(utc_dt)
    calendar = calendar or ("purnimanta" if tradition == "north" else "amanta")
    if not time_exact:
        warnings.append("Birth time is approximate: the Lagna changes about every 2 hours and the Moon pada about every 6 hours. Please verify with the boundary check below.")

    sun, _ = body_lon(jd, "sun")
    moon, _ = body_lon(jd, "moon")
    ayan = swe.get_ayanamsa_ut(jd)
    asc = _asc(jd, lat, lon)
    asc_n, asc_p, asc_rashi = nd.locate(asc)
    _, rflag = swe.calc_ut(jd, swe.SUN, FLAGS)
    ephemeris = "Moshier (built-in)" if rflag & swe.FLG_MOSEPH else "Swiss Ephemeris (data files)"

    planets = []
    for key, abbr, sa, en in L.PLANETS:
        lg, sp = body_lon(jd, key)
        planets.append(_planet_row(key, abbr, sa, en, lg, sp, asc_rashi))
    by_en = {p["name_en"]: p for p in planets}

    # ---- Panchang at the moment of birth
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

    # ---- Vedic day (starts at local sunrise)
    def midnight_jd(d):
        return jd_from_dt(datetime.combine(d, dtime(0, 0)).replace(tzinfo=tz))
    civil = naive.date()
    sunrise_today = _rise_set(midnight_jd(civil), lon, lat, swe.SUN, True, hindu)
    before_sunrise = sunrise_today is not None and jd < sunrise_today
    vedic_date = civil - timedelta(days=1) if before_sunrise else civil
    if sunrise_today is None:
        warnings.append("No sunrise at this latitude/date; the civil date was used for the weekday.")
    jd_v = midnight_jd(vedic_date)
    sunrise = _rise_set(jd_v, lon, lat, swe.SUN, True, hindu)
    sunset = _rise_set(jd_v, lon, lat, swe.SUN, False, hindu)
    moonrise = _rise_set(midnight_jd(civil), lon, lat, swe.MOON, True)
    moonset = _rise_set(midnight_jd(civil), lon, lat, swe.MOON, False)
    wd = (vedic_date.weekday() + 1) % 7   # Sunday = 0
    vara_sa, vara_en = L.VARA[wd]
    periods = None
    if sunrise is not None and sunset is not None and sunset > sunrise:
        periods = {k: {"start": _fmt(a, tz), "end": _fmt(b, tz)} for k, (a, b) in vedic.day_periods(sunrise, sunset, wd).items()}

    # ---- Lunar month (new-moon rule; Adhika/Kshaya masa NOT handled)
    nm = _new_moon_before(jd)
    sun_at_nm, _ = body_lon(nm, "sun")
    amanta_idx = nd.locate(sun_at_nm)[2] % 12
    month_idx = amanta_idx if (calendar == "amanta" or shukla) else (amanta_idx + 1) % 12
    m_sa, m_en = L.LUNAR_MONTH[month_idx]
    sri = nd.rashi_info(nd.locate(sun)[2])

    # ---- Boundary sensitivity (how fragile is the result if the birth time is slightly off?)
    ps, pe = _span(pada_idx, jd)
    ls, le = _span(lambda t: int(_asc(t, lat, lon) // 30), jd, per_day=288, max_days=1.0)
    def bd(s, e):
        return {"since_min": None if s is None else round((jd - s) * 1440, 1), "until_min": None if e is None else round((e - jd) * 1440, 1),
                "start": _fmt(s, tz), "end": _fmt(e, tz)}
    boundaries = {"moon_pada": bd(ps, pe), "lagna": bd(ls, le)}
    for label, b in (("Moon pada", boundaries["moon_pada"]), ("Lagna", boundaries["lagna"])):
        near = [v for v in (b["since_min"], b["until_min"]) if v is not None and v < 10]
        if near:
            warnings.append(f"{label} changes within {min(near):.0f} minutes of this birth time. If the recorded time is even slightly uncertain, confirm it before choosing the name.")

    chart_style = "south" if tradition == "south" else "north"
    if tradition == "east":
        warnings.append("East Indian chart layout is not implemented; the North Indian layout is shown.")

    ph = {p["name_en"]: p["house"] for p in planets}
    houses = vedic.house_lords(asc_rashi, ph)
    nav_asc = vedic.navamsa_rashi(asc)
    navamsa = {"style": chart_style, "asc_rashi": nav_asc,
               "houses": [{"house": h, "rashi": ((nav_asc + h - 2) % 12) + 1} for h in range(1, 13)],
               "planets": [{"abbr": p["abbr"], "house": ((p["navamsa_rashi"] - nav_asc) % 12) + 1, "rashi": p["navamsa_rashi"],
                            "degree": 0, "retrograde": p["retrograde"]} for p in planets]}
    dasha = vedic.vimshottari(moon, utc_dt, datetime.now(UTC), tz)

    return {
        "input": {"local": naive.isoformat(), "utc": utc_dt.isoformat(), "timezone": tzname, "utc_offset": str(aware.utcoffset()),
                  "latitude": lat, "longitude": lon, "tradition": tradition, "calendar": calendar, "warnings": warnings},
        "engine": {"ephemeris": ephemeris, "julian_day_ut": round(jd, 6), "ayanamsa_key": ayanamsa, "node": "True node" if node == "true" else "Mean node",
                   "sunrise_mode": "Disc centre, no refraction (traditional)" if hindu else "Upper limb with refraction (standard)"},
        "ayanamsa": {"name": amap[ayanamsa], "value_deg": round(ayan, 6)},
        "panchang": {
            "vara": {"sa": vara_sa, "en": vara_en, "index": wd, "vedic_date": vedic_date.isoformat(), "before_sunrise": before_sunrise},
            "tithi": {"number": t_num, "sa": t_sa, "en": t_en, "paksha_sa": "शुक्ल" if shukla else "कृष्ण",
                      "paksha_en": "Shukla" if shukla else "Krishna", "start": _fmt(ts, tz), "end": _fmt(te, tz)},
            "nakshatra": {"number": n_num, "sa": nak["sa"], "en": nak["en"], "pada": pada, "start": _fmt(ns, tz), "end": _fmt(ne, tz)},
            "yoga": {"number": y_i + 1, "sa": L.YOGA[y_i][0], "en": L.YOGA[y_i][1], "start": _fmt(ys, tz), "end": _fmt(ye, tz)},
            "karana": {"number": k_i + 1, "sa": k_sa, "en": k_en, "start": _fmt(ks, tz), "end": _fmt(ke, tz)},
            "sunrise": _fmt(sunrise, tz), "sunset": _fmt(sunset, tz), "moonrise": _fmt(moonrise, tz), "moonset": _fmt(moonset, tz),
            "periods": periods,
            "lunar_month": {"sa": m_sa, "en": m_en, "convention": calendar},
            "solar": {"rashi_sa": sri["sa"], "rashi_en": sri["en"], "degrees_in_sign": round(sun % 30, 4)},
            "sun_longitude": round(sun, 6), "moon_longitude": round(moon, 6)},
        "moon": {"longitude": round(moon, 6), "rashi": nd.rashi_info(moon_rashi), "nakshatra": nak, "pada": pada,
                 "janma_akshara": {"en": rec["syllable_en"], "sa": rec["syllable_sa"]}, "pada_record": rec},
        "lagna": {"longitude": round(asc, 6), "rashi": nd.rashi_info(asc_rashi), "degree_in_sign": round(asc % 30, 4),
                  "nakshatra_en": nd.NAKSHATRAS[asc_n - 1]["en"], "pada": asc_p},
        "planets": planets,
        "traditional": {"gana": nak["gana"], "nadi": nak["nadi"], "yoni": nak["yoni"], "varna": None,
                        "deity_sa": nak["deity_sa"], "deity_en": nak["deity_en"], "nakshatra_ruler": nak["ruler"],
                        "rashi_ruler": nd.rashi_info(moon_rashi)["ruler"], "element": nd.rashi_info(moon_rashi)["element"]},
        "kundli": {"style": chart_style, "asc_rashi": asc_rashi, "houses": houses,
                   "planets": [{"abbr": p["abbr"], "house": p["house"], "rashi": p["rashi_number"], "degree": p["degree_in_sign"],
                                "retrograde": p["retrograde"]} for p in planets]},
        "navamsa": navamsa, "dasha": dasha, "yogas": vedic.yogas([by_en[n] for n in by_en]), "boundaries": boundaries,
    }
