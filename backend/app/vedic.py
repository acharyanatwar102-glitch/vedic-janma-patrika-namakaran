"""Pure-Python Vedic computations (no ephemeris needed, fully unit-tested):
Vimshottari dasha, Navamsa (D9), planetary dignity, classical yogas, house lords, daily time-periods."""
from datetime import datetime, timedelta, timezone

DASHA_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7, "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
PLANET_SA = {"Ketu": "केतु", "Venus": "शुक्र", "Sun": "सूर्य", "Moon": "चन्द्र", "Mars": "मङ्गल", "Rahu": "राहु",
             "Jupiter": "गुरु", "Saturn": "शनि", "Mercury": "बुध"}
YEAR_DAYS = 365.25   # documented convention (some software uses 360 or 365.2425)
SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]


def _d(dt, tz):
    return dt.astimezone(tz or timezone.utc).date().isoformat()


def vimshottari(moon_lon: float, birth_dt: datetime, now_dt: datetime | None = None, tz=None) -> dict:
    arc = (moon_lon % 360.0) * 60.0
    nak = min(int(arc // 800), 26)
    frac = (arc - nak * 800) / 800.0
    lord = DASHA_ORDER[nak % 9]
    total = DASHA_YEARS[lord]
    bal_days = total * (1 - frac) * YEAR_DAYS
    start = birth_dt - timedelta(days=total * frac * YEAR_DAYS)
    i0 = DASHA_ORDER.index(lord)
    mds, t = [], start
    for k in range(9):
        L = DASHA_ORDER[(i0 + k) % 9]
        end = t + timedelta(days=DASHA_YEARS[L] * YEAR_DAYS)
        mds.append({"lord": L, "start": t, "end": end})
        t = end

    def antars(md):
        out, s = [], md["start"]
        j0 = DASHA_ORDER.index(md["lord"])
        for j in range(9):
            A = DASHA_ORDER[(j0 + j) % 9]
            e = s + timedelta(days=DASHA_YEARS[md["lord"]] * DASHA_YEARS[A] / 120.0 * YEAR_DAYS)
            out.append({"lord": A, "start": s, "end": e})
            s = e
        return out

    def row(x, with_age=False):
        r = {"lord": x["lord"], "lord_sa": PLANET_SA[x["lord"]], "start": _d(x["start"], tz), "end": _d(x["end"], tz)}
        if with_age:
            r["age_start"] = round(max(0.0, (x["start"] - birth_dt).total_seconds() / 86400 / YEAR_DAYS), 1)
        return r

    first = mds[0]
    res = {"system": "Vimshottari (120-year, Moon nakshatra)", "year_days": YEAR_DAYS,
           "balance": {"lord": lord, "lord_sa": PLANET_SA[lord], "years": int(bal_days // YEAR_DAYS),
                       "months": int((bal_days % YEAR_DAYS) // 30.4375), "days": int(((bal_days % YEAR_DAYS) % 30.4375))},
           "mahadashas": [row(m, True) for m in mds],
           "antardashas": {"mahadasha": lord, "items": [row(a) for a in antars(first) if a["end"] > birth_dt]}}
    if now_dt:
        for m in mds:
            if m["start"] <= now_dt < m["end"]:
                a_now = next((a for a in antars(m) if a["start"] <= now_dt < a["end"]), None)
                res["current"] = {"mahadasha": m["lord"], "mahadasha_sa": PLANET_SA[m["lord"]],
                                  "antardasha": a_now["lord"] if a_now else None, "as_of": _d(now_dt, tz)}
                break
    return res


def navamsa_rashi(lon: float) -> int:
    lon %= 360.0
    sign = int(lon // 30)
    idx = min(int(round((lon - sign * 30) * 60.0, 6) // 200), 8)
    start = {0: 0, 4: 0, 8: 0, 1: 9, 5: 9, 9: 9, 2: 6, 6: 6, 10: 6, 3: 3, 7: 3, 11: 3}[sign]
    return ((start + idx) % 12) + 1


EXALT = {"Sun": 1, "Moon": 2, "Mars": 10, "Mercury": 6, "Jupiter": 4, "Venus": 12, "Saturn": 7}
DEBIL = {"Sun": 7, "Moon": 8, "Mars": 4, "Mercury": 12, "Jupiter": 10, "Venus": 6, "Saturn": 1}
OWN = {"Sun": [5], "Moon": [4], "Mars": [1, 8], "Mercury": [3, 6], "Jupiter": [9, 12], "Venus": [2, 7], "Saturn": [10, 11]}


def dignity(planet: str, rashi: int):
    if EXALT.get(planet) == rashi: return "exalted"
    if DEBIL.get(planet) == rashi: return "debilitated"
    if rashi in OWN.get(planet, []): return "own sign"
    return None


def yogas(planets: list[dict]) -> list[dict]:
    """planets: dicts with name_en, rashi_number, house, dignity. Classical, neutral descriptions."""
    P = {p["name_en"]: p for p in planets}
    out = []
    if ((P["Jupiter"]["rashi_number"] - P["Moon"]["rashi_number"]) % 12) in (0, 3, 6, 9):
        out.append({"sa": "गजकेसरी योग", "en": "Gaja Kesari Yoga", "note": "Jupiter is in a kendra (1st/4th/7th/10th) from the Moon."})
    if P["Sun"]["rashi_number"] == P["Mercury"]["rashi_number"]:
        out.append({"sa": "बुधादित्य योग", "en": "Budha-Aditya Yoga", "note": "Sun and Mercury are in the same sign."})
    if P["Moon"]["rashi_number"] == P["Mars"]["rashi_number"]:
        out.append({"sa": "चन्द्र-मङ्गल योग", "en": "Chandra-Mangala Yoga", "note": "Moon and Mars are in the same sign."})
    mp = {"Mars": ("रुचक योग", "Ruchaka Yoga"), "Mercury": ("भद्र योग", "Bhadra Yoga"), "Jupiter": ("हंस योग", "Hamsa Yoga"),
          "Venus": ("मालव्य योग", "Malavya Yoga"), "Saturn": ("शश योग", "Shasha Yoga")}
    for name, (sa, en) in mp.items():
        p = P[name]
        if p["house"] in (1, 4, 7, 10) and p["dignity"] in ("own sign", "exalted"):
            out.append({"sa": sa, "en": f"{en} (Pancha Mahapurusha)", "note": f"{name} is in its {p['dignity']} in a kendra from the Lagna."})
    return out


def house_lords(asc_rashi: int, planet_house: dict) -> list[dict]:
    res = []
    for h in range(1, 13):
        rashi = ((asc_rashi + h - 2) % 12) + 1
        lord = SIGN_LORD[rashi - 1]
        res.append({"house": h, "rashi": rashi, "lord": lord, "lord_sa": PLANET_SA.get(lord, lord), "lord_house": planet_house.get(lord)})
    return res


RAHU_PART = [8, 2, 7, 5, 6, 4, 3]    # index = weekday, Sunday = 0 (eighth-parts of daytime)
YAMA_PART = [5, 4, 3, 2, 1, 7, 6]
GULIKA_PART = [7, 6, 5, 4, 3, 2, 1]


def day_periods(sunrise: float, sunset: float, weekday_sun0: int) -> dict:
    """JD pairs. Daytime split in 8 equal parts (Rahu Kalam, Yamaganda, Gulika) and 15 parts (Abhijit = 8th)."""
    ln = sunset - sunrise
    def part(n): return (sunrise + (n - 1) * ln / 8.0, sunrise + n * ln / 8.0)
    return {"rahu_kalam": part(RAHU_PART[weekday_sun0]), "yamaganda": part(YAMA_PART[weekday_sun0]),
            "gulika_kalam": part(GULIKA_PART[weekday_sun0]), "abhijit": (sunrise + 7 * ln / 15.0, sunrise + 8 * ln / 15.0)}
