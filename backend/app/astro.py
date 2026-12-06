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

from . import interpret, vedic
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


def _planet_row(key, abbr, sa, en, lon, spd, asc_rashi, asc_lon):
    n, p, r = nd.locate(lon)
    ri = nd.rashi_info(r)
    return {"key": key, "abbr": abbr, "name_sa": sa, "name_en": en, "longitude": round(lon, 6),
            "rashi_number": r, "rashi_sa": ri["sa"], "rashi_en": ri["en"],
            "degree_in_sign": round(lon % 30, 4), "house": ((r - asc_rashi) % 12) + 1,
            "retrograde": spd < 0 or key in ("rahu", "ketu"),
            "nakshatra_en": nd.NAKSHATRAS[n - 1]["en"], "nakshatra_sa": nd.NAKSHATRAS[n - 1]["sa"], "pada": p,
            "house_chalit": vedic.chalit_house(lon, asc_lon),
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
    if utc_dt.year < 1970:
        warnings.append("Historical time-zone rules before 1970 may be approximate. Please verify the UTC offset that was in force at the birthplace on that date.")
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
        planets.append(_planet_row(key, abbr, sa, en, lg, sp, asc_rashi, asc))
    for p in planets:
        p["combust"] = vedic.is_combust(p["name_en"], p["longitude"], sun, p["retrograde"])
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

    next_sunrise = _rise_set(midnight_jd(vedic_date + timedelta(days=1)), lon, lat, swe.SUN, True, hindu)
    hora = None
    if sunrise is not None and sunset is not None and next_sunrise is not None and sunrise <= jd < next_sunrise:
        hora = vedic.hora_at(jd, sunrise, sunset, next_sunrise, wd)
    ishta = vedic.ishta_kala((jd - sunrise) * 1440.0) if sunrise is not None and jd >= sunrise else None

    def snapshot(offset):
        d = civil + timedelta(days=offset)
        sr = _rise_set(midnight_jd(d), lon, lat, swe.SUN, True, hindu)
        j = sr if sr is not None else midnight_jd(d) + 0.25
        tn = tithi_idx(j) + 1
        t_sa2, t_en2 = L.tithi(tn)
        nk = nd.NAKSHATRAS[nak_idx(j)]
        va = L.VARA[(d.weekday() + 1) % 7]
        return {"offset_days": offset, "date": d.isoformat(), "vara_sa": va[0], "vara_en": va[1],
                "tithi_sa": t_sa2, "tithi_en": t_en2, "tithi_group": vedic.tithi_group(tn),
                "paksha_en": "Shukla" if elongation(j) < 180.0 else "Krishna", "nakshatra_sa": nk["sa"], "nakshatra_en": nk["en"]}
    namakaran = [snapshot(o) for o in (10, 11, 12)]
    chog = hora_tbl = None
    if sunrise is not None and sunset is not None and next_sunrise is not None and sunrise < sunset < next_sunrise:
        chog = [{**c, "start": _fmt(c["start"], tz), "end": _fmt(c["end"], tz)} for c in vedic.choghadiya(sunrise, sunset, next_sunrise, wd)]
        hora_tbl = [{**h, "start": _fmt(h["start"], tz), "end": _fmt(h["end"], tz)} for h in vedic.hora_table(sunrise, sunset, next_sunrise, wd)]

    # ---- Lunar month (new-moon rule; Adhika/Kshaya masa NOT handled)
    nm = _new_moon_before(jd)
    sun_at_nm, _ = body_lon(nm, "sun")
    amanta_idx = nd.locate(sun_at_nm)[2] % 12
    try:
        nm2 = _new_moon_before(nm + 30.5)
        r_a, r_b = nd.locate(sun_at_nm)[2], nd.locate(body_lon(nm2, "sun")[0])[2]
        adhika = r_a == r_b                      # a lunar month without a sankranti is Adhika
        kshaya = ((r_b - r_a) % 12) == 2
    except Exception:
        adhika = kshaya = False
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

    try:
        cmp_rows = ayanamsa_check(jd, lat, lon, ayanamsa)
    except Exception:
        cmp_rows = []
    finally:
        swe.set_sid_mode(getattr(swe, AYANAMSAS[ayanamsa][1]), 0, 0)
    comparison = {"rows": cmp_rows, "syllable_agrees": len({(r["nakshatra_en"], r["pada"]) for r in cmp_rows}) <= 1,
                  "lagna_agrees": len({r["lagna_en"] for r in cmp_rows}) <= 1}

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
            "lunar_month": {"sa": m_sa, "en": m_en, "convention": calendar, "adhika": adhika, "kshaya": kshaya},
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
        "charts": {"chandra": vedic.build_chart(moon_rashi, planets, chart_style)},
        "vargas": vedic.vargas(asc, planets), "karakas": vedic.chara_karakas(planets),
        "aspects": vedic.aspects(planets), "conjunctions": vedic.conjunctions(planets),
        "mool": vedic.mool_info(n_num, pada), "ishta_kala": ishta, "hora": hora, "namakaran": namakaran,
        "rashi_names": [{"sa": r[0], "en": r[1]} for r in nd.RASHIS],
        "ayanamsa_comparison": comparison, "choghadiya": chog, "hora_table": hora_tbl,
        "interpretation": interpret.build(planets, houses, nd.rashi_info(moon_rashi)["ruler"], moon_rashi),
    }


def time_range(date, start, end, lat, lon, timezone_name=None, ayanamsa="lahiri", node="mean", step=2):
    """Which Lagna / Moon pada / Janma Akshara are possible inside an uncertain birth-time window (max 6 hours)."""
    with _lock:
        amap = available_ayanamsas()
        swe.set_sid_mode(getattr(swe, AYANAMSAS[ayanamsa if ayanamsa in amap else "lahiri"][1]), 0, 0)
        _cfg["node"] = swe.TRUE_NODE if node == "true" else swe.MEAN_NODE
        tzname = timezone_name or resolve_timezone(lat, lon)
        if not tzname:
            raise ValueError("Could not determine the timezone; please enter an IANA timezone name.")
        h0, m0 = (int(x) for x in start.split(":")[:2])
        h1, m1 = (int(x) for x in end.split(":")[:2])
        m_start, m_end = h0 * 60 + m0, h1 * 60 + m1
        if m_end <= m_start or m_end - m_start > 360:
            raise ValueError("End time must be after start time, within a 6-hour window.")
        step = max(1, min(int(step), 10))
        segs, cur = [], None
        for m in range(m_start, m_end + 1, step):
            hh, mm = divmod(m, 60)
            _, _, utc_dt, _ = local_to_utc(date, f"{hh:02d}:{mm:02d}", tzname)
            jd = jd_from_dt(utc_dt)
            moon, _ = body_lon(jd, "moon")
            nk, pd, _ = nd.locate(moon)
            lag = nd.locate(_asc(jd, lat, lon))[2]
            key = (lag, nk, pd)
            if cur is None or cur["key"] != key:
                if cur is not None:
                    cur["end"] = f"{hh:02d}:{mm:02d}"
                    segs.append(cur)
                rec = nd.pada_record(nk, pd)
                cur = {"key": key, "start": f"{hh:02d}:{mm:02d}", "end": None, "lagna_en": nd.rashi_info(lag)["en"], "lagna_sa": nd.rashi_info(lag)["sa"],
                       "nakshatra_en": rec["nakshatra_en"], "nakshatra_sa": rec["nakshatra_sa"], "pada": pd,
                       "syllable_en": rec["syllable_en"], "syllable_sa": rec["syllable_sa"], "moon_rashi_en": rec["rashi_en"]}
        if cur is not None:
            cur["end"] = f"{m_end // 60:02d}:{m_end % 60:02d}"
            segs.append(cur)
        for sg in segs:
            sg.pop("key", None)
        return {"timezone": tzname, "segments": segs, "syllables": sorted({x["syllable_sa"] for x in segs}),
                "lagnas": sorted({x["lagna_en"] for x in segs})}


def ayanamsa_check(jd, lat, lon, chosen):
    """Moon nakshatra/pada/syllable and Lagna under every available ayanamsa (shows how method-sensitive the result is)."""
    rows = []
    for key, (name, const) in AYANAMSAS.items():
        if not hasattr(swe, const):
            continue
        swe.set_sid_mode(getattr(swe, const), 0, 0)
        moon, _ = body_lon(jd, "moon")
        nk, pd, mr = nd.locate(moon)
        lag = nd.locate(_asc(jd, lat, lon))[2]
        rec = nd.pada_record(nk, pd)
        rows.append({"key": key, "name": name, "value_deg": round(swe.get_ayanamsa_ut(jd), 4), "nakshatra_en": rec["nakshatra_en"],
                     "pada": pd, "syllable_sa": rec["syllable_sa"], "syllable_en": rec["syllable_en"],
                     "moon_rashi_en": nd.rashi_info(mr)["en"], "lagna_en": nd.rashi_info(lag)["en"]})
    swe.set_sid_mode(getattr(swe, AYANAMSAS[chosen][1]), 0, 0)
    return rows


def self_test() -> dict:
    """Sanity-check the installed ephemeris against well-known J2000 reference values."""
    with _lock:
        swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
        jd = swe.julday(2000, 1, 1, 12.0)
        trop = FLAGS & ~swe.FLG_SIDEREAL
        _, rflag = swe.calc_ut(jd, swe.SUN, FLAGS)
        out = []

        def chk(name, got, exp, tol):
            diff = abs(((got - exp + 180.0) % 360.0) - 180.0)
            out.append({"name": name, "expected": exp, "got": round(got, 4), "tolerance": tol, "ok": diff <= tol})
        chk("Lahiri ayanamsa at J2000 (degrees)", swe.get_ayanamsa_ut(jd), 23.857, 0.03)
        chk("Sun tropical longitude at J2000", swe.calc_ut(jd, swe.SUN, trop)[0][0] % 360.0, 280.37, 0.1)
        chk("Moon tropical longitude at J2000", swe.calc_ut(jd, swe.MOON, trop)[0][0] % 360.0, 223.32, 0.15)
        chk("Mean lunar node tropical longitude at J2000", swe.calc_ut(jd, swe.MEAN_NODE, trop)[0][0] % 360.0, 125.04, 0.1)
        sid = swe.calc_ut(jd, swe.SUN, FLAGS)[0][0] % 360.0
        chk("Sidereal Sun = tropical Sun minus ayanamsa", sid, (280.37 - swe.get_ayanamsa_ut(jd)) % 360.0, 0.1)
        return {"ephemeris": "Moshier (built-in)" if rflag & swe.FLG_MOSEPH else "Swiss Ephemeris (data files)",
                "checks": out, "all_ok": all(c["ok"] for c in out),
                "note": "Reference values are standard J2000 figures; these checks catch a broken install or wrong mode, not small differences between software."}


def month_panchang(year, month, lat, lon, timezone_name=None, ayanamsa="lahiri", node="mean", sunrise_mode="standard"):
    """Daily Panchang for a month: tithi, nakshatra, yoga, karana and Moon sign at local sunrise, with end times."""
    import calendar as _cal
    from datetime import date as _date
    with _lock:
        amap = available_ayanamsas()
        ay = ayanamsa if ayanamsa in amap else "lahiri"
        swe.set_sid_mode(getattr(swe, AYANAMSAS[ay][1]), 0, 0)
        _cfg["node"] = swe.TRUE_NODE if node == "true" else swe.MEAN_NODE
        hindu = sunrise_mode == "hindu"
        tzname = timezone_name or resolve_timezone(lat, lon)
        if not tzname:
            raise ValueError("Could not determine the timezone; please enter an IANA timezone name.")
        tz = ZoneInfo(tzname)
        days = []
        for dnum in range(1, _cal.monthrange(year, month)[1] + 1):
            d = _date(year, month, dnum)
            j0 = jd_from_dt(datetime.combine(d, dtime(0, 0)).replace(tzinfo=tz))
            sr = _rise_set(j0, lon, lat, swe.SUN, True, hindu)
            ss = _rise_set(j0, lon, lat, swe.SUN, False, hindu)
            j = sr if sr is not None else j0 + 0.25
            tn = tithi_idx(j) + 1
            t_sa, t_en = L.tithi(tn)
            nk = nd.NAKSHATRAS[nak_idx(j)]
            yg = L.YOGA[yoga_idx(j)]
            ka = L.karana(karana_idx(j))
            moon, _ = body_lon(j, "moon")
            va = L.VARA[(d.weekday() + 1) % 7]
            days.append({"date": d.isoformat(), "day": dnum, "vara_sa": va[0], "vara_en": va[1],
                         "sunrise": _fmt(sr, tz), "sunset": _fmt(ss, tz),
                         "tithi": {"number": tn, "sa": t_sa, "en": t_en, "paksha_en": "Shukla" if elongation(j) < 180.0 else "Krishna",
                                   "end": _fmt(_edge(tithi_idx, j, +1), tz)},
                         "nakshatra": {"sa": nk["sa"], "en": nk["en"], "end": _fmt(_edge(nak_idx, j, +1), tz)},
                         "yoga": {"sa": yg[0], "en": yg[1]}, "karana": {"sa": ka[0], "en": ka[1]},
                         "moon_rashi_sa": nd.rashi_info(nd.locate(moon)[2])["sa"], "moon_rashi_en": nd.rashi_info(nd.locate(moon)[2])["en"],
                         "mark": {11: "Ekadashi", 15: "Purnima", 30: "Amavasya"}.get(tn)})
        return {"timezone": tzname, "year": year, "month": month, "ayanamsa": amap[ay], "days": days,
                "note": "Values are those prevailing at local sunrise (udaya). End times are local. Observance dates (e.g. Ekadashi vrata) follow additional rules; confirm with a priest."}
