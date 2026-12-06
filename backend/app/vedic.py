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


# ---------------- v3: vargas, karakas, aspects, combustion, hora, mool, tithi groups ----------------
def hora_sign(rashi: int, deg: float) -> int:
    first = deg < 15
    return (5 if first else 4) if rashi % 2 == 1 else (4 if first else 5)     # Leo = Sun's hora, Cancer = Moon's


def varga_rashi(lon: float, n: int) -> int:
    lon %= 360.0
    s0 = int(lon // 30)
    deg = lon - s0 * 30
    if n == 1: return s0 + 1
    if n == 2: return hora_sign(s0 + 1, deg)
    if n == 9: return navamsa_rashi(lon)
    odd = s0 % 2 == 0                                                           # Aries (index 0) is an odd sign
    parts = {3: 3, 4: 4, 7: 7, 10: 10, 12: 12}[n]
    idx = min(int(round(deg * 60.0, 6) // (1800.0 / parts)), parts - 1)
    if n == 3: return ((s0 + (0, 4, 8)[idx]) % 12) + 1
    if n == 4: return ((s0 + (0, 3, 6, 9)[idx]) % 12) + 1
    if n == 7: return (((s0 if odd else s0 + 6) + idx) % 12) + 1
    if n == 10: return (((s0 if odd else s0 + 8) + idx) % 12) + 1
    return ((s0 + idx) % 12) + 1                                                # D12


VARGAS = [1, 2, 3, 4, 7, 9, 10, 12]


def vargas(asc_lon: float, planets: list[dict]) -> dict:
    rows = [{"name_en": "Lagna", "name_sa": "लग्न", "values": [varga_rashi(asc_lon, n) for n in VARGAS]}]
    for p in planets:
        rows.append({"name_en": p["name_en"], "name_sa": p["name_sa"], "values": [varga_rashi(p["longitude"], n) for n in VARGAS]})
    return {"columns": [f"D{n}" for n in VARGAS], "rows": rows}


KARAKA_NAMES = [("Atmakaraka", "आत्मकारक"), ("Amatyakaraka", "अमात्यकारक"), ("Bhratrikaraka", "भ्रातृकारक"), ("Matrikaraka", "मातृकारक"),
                ("Putrakaraka", "पुत्रकारक"), ("Gnatikaraka", "ज्ञातिकारक"), ("Darakaraka", "दारकारक")]
SEVEN = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")


def chara_karakas(planets: list[dict]) -> list[dict]:
    seven = sorted([p for p in planets if p["name_en"] in SEVEN], key=lambda p: -p["degree_in_sign"])
    return [{"karaka": k, "karaka_sa": ksa, "planet": p["name_en"], "planet_sa": p["name_sa"], "degree": p["degree_in_sign"]}
            for (k, ksa), p in zip(KARAKA_NAMES, seven)]


ASPECTS = {"Sun": [7], "Moon": [7], "Mercury": [7], "Venus": [7], "Mars": [4, 7, 8], "Jupiter": [5, 7, 9], "Saturn": [3, 7, 10]}


def aspects(planets: list[dict]) -> list[dict]:
    out = []
    for p in planets:
        if p["name_en"] not in ASPECTS:
            continue
        houses = [((p["house"] + n - 2) % 12) + 1 for n in ASPECTS[p["name_en"]]]
        hit = [q["name_en"] for q in planets if q["house"] in houses and q["name_en"] != p["name_en"]]
        out.append({"planet": p["name_en"], "planet_sa": p["name_sa"], "houses": houses, "aspects_planets": hit})
    return out


def conjunctions(planets: list[dict]) -> list[dict]:
    g = {}
    for p in planets:
        g.setdefault(p["rashi_number"], []).append(p["name_en"])
    return [{"rashi": r, "planets": v} for r, v in sorted(g.items()) if len(v) > 1]


COMBUST_ORB = {"Moon": 12, "Mars": 17, "Mercury": 14, "Jupiter": 11, "Venus": 10, "Saturn": 15}
COMBUST_ORB_RETRO = {"Mercury": 12, "Venus": 8}


def is_combust(name: str, lon: float, sun_lon: float, retrograde: bool) -> bool:
    if name not in COMBUST_ORB:
        return False
    orb = COMBUST_ORB_RETRO.get(name, COMBUST_ORB[name]) if retrograde else COMBUST_ORB[name]
    sep = abs(((lon - sun_lon + 180.0) % 360.0) - 180.0)
    return sep <= orb


MOOL = {1, 9, 10, 18, 19, 27}                    # Ashwini, Ashlesha, Magha, Jyeshtha, Mula, Revati
GANDANTA = {(27, 4), (1, 1), (9, 4), (10, 1), (18, 4), (19, 1)}   # water-fire sign junctions


def mool_info(nak: int, pada: int) -> dict:
    return {"is_mool": nak in MOOL, "at_junction": (nak, pada) in GANDANTA,
            "note": ("Traditionally, many families perform a customary shanti ritual after a birth in this nakshatra; practice varies by family and region. Please consult your family priest."
                     if nak in MOOL else "This is not one of the six Mool (Gandmool) nakshatras.")}


def ishta_kala(minutes_since_sunrise: float) -> dict:
    g = minutes_since_sunrise / 24.0
    gh = int(g)
    return {"minutes_since_sunrise": round(minutes_since_sunrise, 1), "ghati": gh, "pala": int((g - gh) * 60)}


HORA_SEQ = ["Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter", "Mars"]
WEEKDAY_LORD = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]


def hora_at(jd: float, sunrise: float, sunset: float, next_sunrise: float, weekday_sun0: int) -> dict:
    if sunrise <= jd < sunset:
        i = int((jd - sunrise) / ((sunset - sunrise) / 12.0))
    else:
        i = 12 + int((jd - sunset) / ((next_sunrise - sunset) / 12.0))
    i = max(0, min(i, 23))
    lord = HORA_SEQ[(HORA_SEQ.index(WEEKDAY_LORD[weekday_sun0]) + i) % 7]
    return {"number": i + 1, "lord": lord, "lord_sa": PLANET_SA[lord], "is_day": i < 12}


def tithi_group(n: int) -> str:
    return ["Nanda", "Bhadra", "Jaya", "Rikta", "Purna"][((n - 1) % 15) % 5]


def build_chart(asc_rashi: int, planets: list[dict], style: str) -> dict:
    return {"style": style, "asc_rashi": asc_rashi,
            "houses": [{"house": h, "rashi": ((asc_rashi + h - 2) % 12) + 1} for h in range(1, 13)],
            "planets": [{"abbr": p["abbr"], "house": ((p["rashi_number"] - asc_rashi) % 12) + 1, "rashi": p["rashi_number"],
                         "degree": p["degree_in_sign"], "retrograde": p["retrograde"]} for p in planets]}


CHOG_ORDER = ["Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog"]
CHOG_SA = {"Udveg": "उद्वेग", "Char": "चर", "Labh": "लाभ", "Amrit": "अमृत", "Kaal": "काल", "Shubh": "शुभ", "Rog": "रोग"}
CHOG_DAY_START = [0, 3, 6, 2, 5, 1, 4]       # Sunday..Saturday -> Udveg, Amrit, Rog, Labh, Shubh, Char, Kaal
CHOG_GOOD = {"Amrit", "Shubh", "Labh", "Char"}
CHOG_NIGHT_ORDER = ["Shubh", "Amrit", "Char", "Rog", "Kaal", "Labh", "Udveg"]    # night cycle; starts at index 2 x weekday (Sunday = 0)


def choghadiya(sunrise: float, sunset: float, next_sunrise: float, wd: int) -> list:
    """16 Choghadiya periods (8 day + 8 night) using the standard day and night cycles."""
    out = []
    dl, nl = (sunset - sunrise) / 8.0, (next_sunrise - sunset) / 8.0
    for part, t0, ln, order, first in (("day", sunrise, dl, CHOG_ORDER, CHOG_DAY_START[wd]),
                                       ("night", sunset, nl, CHOG_NIGHT_ORDER, (2 * wd) % 7)):
        for i in range(8):
            name = order[(first + i) % 7]
            out.append({"period": part, "index": i + 1, "name": name, "name_sa": CHOG_SA[name], "good": name in CHOG_GOOD,
                        "start": t0 + i * ln, "end": t0 + (i + 1) * ln})
    return out


def hora_table(sunrise: float, sunset: float, next_sunrise: float, wd: int) -> list:
    out = []
    dl, nl = (sunset - sunrise) / 12.0, (next_sunrise - sunset) / 12.0
    i0 = HORA_SEQ.index(WEEKDAY_LORD[wd])
    for i in range(24):
        lord = HORA_SEQ[(i0 + i) % 7]
        a = sunrise + i * dl if i < 12 else sunset + (i - 12) * nl
        b = a + (dl if i < 12 else nl)
        out.append({"number": i + 1, "lord": lord, "lord_sa": PLANET_SA[lord], "is_day": i < 12, "start": a, "end": b})
    return out


def chalit_house(lon: float, asc_lon: float) -> int:
    """Equal-house Bhava Chalit: the Lagna degree is the middle of house 1; each house spans 30 degrees (middle +/- 15)."""
    return int(((lon - asc_lon + 15.0) % 360.0) // 30.0) + 1
