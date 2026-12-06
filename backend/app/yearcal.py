"""Yearly Panchang and computed festival calendar.

Everything is derived from astronomy: new moons define lunar months (Adhika detected from the missing sankranti), tithi/nakshatra/yoga
boundaries come from exact crossings of the Moon/Sun angles, and festivals are placed by rule (udaya tithi or kala-vyapini).
"""
import math
from bisect import bisect_right
from datetime import date as _date, datetime, time as dtime, timedelta
from zoneinfo import ZoneInfo

import swisseph as swe

from . import astro
from .astro import _fmt, _lock, _new_moon_before, _rise_set, body_lon, dt_from_jd, elongation, jd_from_dt
from .data import labels as L
from .data import nakshatra_data as nd
from .data.festivals import EKADASHI, EKADASHI_ADHIKA, FESTIVALS, MONTHLY
from .timeutil import resolve_timezone

NISHITA_HALF = 0.0167   # about 24 minutes


def _cross(angle_fn, jd, step, bracket):
    """Next JD (after jd) where angle_fn passes the next multiple of `step` degrees; returns (jd, index_after)."""
    a0 = angle_fn(jd) % 360.0
    target = (math.floor(a0 / step + 1e-9) + 1) * step
    g = lambda t: ((angle_fn(t) - target + 180.0) % 360.0) - 180.0
    lo, hi, n = jd, jd + bracket, 0
    while g(hi) < 0 and n < 40:
        lo, hi, n = hi, hi + bracket, n + 1
    for _ in range(40):
        mid = (lo + hi) / 2.0
        if g(mid) < 0: lo = mid
        else: hi = mid
    return (lo + hi) / 2.0, int(round(target / step)) % int(round(360.0 / step))


def _boundaries(angle_fn, step, bracket, jd0, jd1):
    """Boundary list [(jd, index_after)] and index at jd0."""
    start_idx = int(math.floor((angle_fn(jd0) % 360.0) / step + 1e-9))
    out, t = [], jd0
    while True:
        tn, idx = _cross(angle_fn, t, step, bracket)
        out.append((tn, idx))
        if tn > jd1: break
        t = tn + 1e-4
    return start_idx, out


class _Track:
    def __init__(self, start_idx, bounds, jd0):
        self.times = [b[0] for b in bounds]; self.idx = [start_idx] + [b[1] for b in bounds]; self.jd0 = jd0
    def at(self, jd):
        i = bisect_right(self.times, jd)
        end = self.times[i] if i < len(self.times) else None
        start = self.times[i - 1] if i > 0 else self.jd0
        return self.idx[i], start, end
    def intervals(self):
        out = []
        for i in range(len(self.times)):
            s = self.times[i - 1] if i > 0 else self.jd0
            out.append((self.idx[i], s, self.times[i]))
        return out


def kala_window(kind, sr, ss, nsr, mr):
    """(start, end) in JD; start == end for instants. None if not available."""
    ln = ss - sr
    if kind == "udaya": return (sr, sr)
    if kind == "sunset": return (ss, ss)
    if kind == "moonrise": return (mr, mr) if mr is not None else None
    if kind == "pratah": return (sr, sr + ln / 5)
    if kind == "sangava": return (sr + ln / 5, sr + 2 * ln / 5)
    if kind == "madhyahna": return (sr + 2 * ln / 5, sr + 3 * ln / 5)
    if kind == "aparahna": return (sr + 3 * ln / 5, sr + 4 * ln / 5)
    if kind == "purvahna": return (sr, sr + ln / 2)
    if kind == "pradosh": return (ss, ss + 0.1)
    if kind == "nishita":
        c = (ss + nsr) / 2.0
        return (c - NISHITA_HALF, c + NISHITA_HALF)
    return (sr, sr)


def _overlap(s, e, win):
    if win is None: return 0.0
    a, b = win
    if a == b: return 1.0 if s <= a < e else 0.0
    return max(0.0, min(e, b) - max(s, a)) / (b - a)


def year_panchang(year, lat, lon, timezone_name=None, ayanamsa="lahiri", node="mean", sunrise_mode="standard"):
    with _lock:
        amap = astro.available_ayanamsas(); ay = ayanamsa if ayanamsa in amap else "lahiri"
        swe.set_sid_mode(getattr(swe, astro.AYANAMSAS[ay][1]), 0, 0)
        astro._cfg["node"] = swe.TRUE_NODE if node == "true" else swe.MEAN_NODE
        hindu = sunrise_mode == "hindu"
        tzname = timezone_name or resolve_timezone(lat, lon)
        if not tzname: raise ValueError("Could not determine the timezone; please enter an IANA timezone name.")
        tz = ZoneInfo(tzname)
        mid = lambda d: jd_from_dt(datetime.combine(d, dtime(0, 0)).replace(tzinfo=tz))
        d0, d1 = _date(year, 1, 1), _date(year, 12, 31)
        first, last = d0 - timedelta(days=3), d1 + timedelta(days=4)
        j0, j1 = mid(first), mid(last)

        # --- tracks (exact crossings)
        sun_l = lambda t: body_lon(t, "sun")[0]; moon_l = lambda t: body_lon(t, "moon")[0]
        t_start, t_b = _boundaries(elongation, 12.0, 1.4, j0, j1)
        n_start, n_b = _boundaries(moon_l, 360.0 / 27, 1.4, j0, j1)
        y_start, y_b = _boundaries(lambda t: (sun_l(t) + moon_l(t)) % 360.0, 360.0 / 27, 1.4, j0, j1)
        tith, nak, yog = _Track(t_start, t_b, j0), _Track(n_start, n_b, j0), _Track(y_start, y_b, j0)

        # --- lunar months from new moons
        nms = [_new_moon_before(j0)]
        while nms[-1] < j1 + 5: nms.append(_new_moon_before(nms[-1] + 30.5))
        months = []
        for a, b in zip(nms, nms[1:]):
            ra, rb = nd.locate(sun_l(a))[2], nd.locate(sun_l(b))[2]
            months.append({"start": a, "end": b, "idx": ra % 12, "adhika": ra == rb})
        mstarts = [m["start"] for m in months]
        def month_at(jd):
            i = max(0, min(bisect_right(mstarts, jd) - 1, len(months) - 1)); return months[i]

        # --- day table (internal + output)
        days, by_date = [], {}
        cur = first
        while cur <= last:
            jm = mid(cur)
            sr, ss = _rise_set(jm, lon, lat, swe.SUN, True, hindu), _rise_set(jm, lon, lat, swe.SUN, False, hindu)
            mr = _rise_set(jm, lon, lat, swe.MOON, True)
            if mr is not None and mr >= jm + 1.0: mr = None
            sr = sr if sr is not None else jm + 0.25; ss = ss if ss is not None else jm + 0.75
            rec = {"date": cur, "sr": sr, "ss": ss, "mr": mr}
            days.append(rec); by_date[cur] = rec; cur += timedelta(days=1)
        for i, r in enumerate(days): r["nsr"] = days[i + 1]["sr"] if i + 1 < len(days) else r["sr"] + 1.0

        # --- festival placement
        def local_date(jd): return dt_from_jd(jd).astimezone(tz).date()
        def place(tithi_iv, kind):
            _, s, e = tithi_iv
            cands = [by_date[d] for d in (local_date(s) + timedelta(days=k) for k in (-1, 0, 1, 2)) if d in by_date]
            cands += [by_date[d] for d in (local_date(e) + timedelta(days=k) for k in (0, 1)) if d in by_date and by_date[d] not in cands]
            sc = sorted(((_overlap(s, e, kala_window(kind, c["sr"], c["ss"], c["nsr"], c["mr"])), c["date"]) for c in cands), key=lambda x: (-x[0], x[1]))
            if not sc or sc[0][0] <= 0.0: return local_date(s), None
            alt = sc[1][1] if len(sc) > 1 and sc[1][0] >= 0.25 and sc[1][1] != sc[0][1] else None
            return sc[0][1], alt
        fest = []
        def add(dt, name_en, name_sa, kind, note, iv, kclass, alt=None):
            if not (d0 <= dt <= d1): return
            fest.append({"date": dt.isoformat(), "weekday_en": L.VARA[(dt.weekday() + 1) % 7][1], "weekday_sa": L.VARA[(dt.weekday() + 1) % 7][0], "name_en": name_en, "name_sa": name_sa,
                         "kind": kind, "note": note, "tithi_start": _fmt(iv[1], tz), "tithi_end": _fmt(iv[2], tz), "kala": kclass,
                         "also": alt.isoformat() if alt else None})
        ivs = tith.intervals()
        def month_of(iv): return month_at((iv[1] + (iv[2] or iv[1] + 1)) / 2)
        by_num = {}
        for iv in ivs:
            if iv[2] is None: continue
            by_num.setdefault(iv[0] + 1, []).append(iv)
        for fid, en, sa, m, t, kala, kind, note in FESTIVALS:
            for iv in by_num.get(t, []):
                mo = month_of(iv)
                if mo["adhika"] or mo["idx"] != m: continue
                dt, alt = place(iv, kala); add(dt, en, sa, kind, note, iv, kala, alt)
                if fid == "holika_dahan": add(dt + timedelta(days=1), "Holi (Rangwali / Dhulandi)", "होली", "festival", "Day after Holika Dahan.", iv, "derived")
        for fid, en, sa, tlist, kala, kind, note in MONTHLY:
            for t in tlist:
                for iv in by_num.get(t, []):
                    mo = month_of(iv); dt, alt = place(iv, kala)
                    name_en, name_sa = en, sa
                    if fid == "ekadashi":
                        krishna = t > 15
                        if mo["adhika"]: ne, ns = (EKADASHI_ADHIKA[0], EKADASHI_ADHIKA[2]) if krishna else (EKADASHI_ADHIKA[1], EKADASHI_ADHIKA[3])
                        else:
                            pm = (mo["idx"] + (1 if krishna else 0)) % 12; e4 = EKADASHI[pm]
                            ne, ns = (e4[0], e4[2]) if krishna else (e4[1], e4[3])
                        name_en, name_sa = f"{ne} Ekadashi", f"{ns} एकादशी"
                    elif fid in ("masik_shivaratri",) and not mo["adhika"] and mo["idx"] == 10: continue    # Maha Shivaratri month
                    add(dt, name_en + (" (Adhika month)" if mo["adhika"] and fid != "ekadashi" else ""), name_sa, kind, note, iv, kala, alt)

        # --- sankrantis
        sank = []
        t = j0
        for _ in range(16):
            tn, idx = _cross(sun_l, t, 30.0, 35.0)
            t = tn + 1.0
            dtl = dt_from_jd(tn).astimezone(tz)
            if not (d0 <= dtl.date() <= d1 + timedelta(days=0)): continue
            ri = nd.rashi_info(idx + 1)
            rec = by_date.get(dtl.date()); day_of = dtl.date() if (rec is None or tn < rec["ss"]) else dtl.date() + timedelta(days=1)
            sank.append({"rashi_sa": ri["sa"], "rashi_en": ri["en"], "name_en": "Makar Sankranti" if idx == 9 else f"{ri['en']} Sankranti", "name_sa": "मकर संक्रान्ति" if idx == 9 else f"{ri['sa']} संक्रान्ति",
                         "time": dtl.isoformat(timespec="minutes"), "observed": day_of.isoformat()})
            if idx == 9: add(day_of, "Makar Sankranti", "मकर संक्रान्ति", "festival", "Sun enters Makara (sidereal); observed on the day of ingress if it occurs before sunset, else the next day.", (0, tn, tn), "sankranti")

        fest.sort(key=lambda x: (x["date"], x["name_en"]))
        fmap = {}
        for f_ in fest: fmap.setdefault(f_["date"], []).append(f_)

        # --- output days
        out = []
        for r in days:
            if not (d0 <= r["date"] <= d1): continue
            sr = r["sr"]; ti, ts, te = tith.at(sr); ni, ns_, ne = nak.at(sr); yi, ys, ye = yog.at(sr)
            el = elongation(sr); ka = L.karana(int(el // 6)); mo = month_at(sr)
            ta, te_ = L.tithi(ti + 1); nk = nd.NAKSHATRAS[ni]; moon = nd.rashi_info(nd.locate(moon_l(sr))[2])
            pm_idx = (mo["idx"] + (0 if el < 180.0 else 1)) % 12
            va = L.VARA[(r["date"].weekday() + 1) % 7]
            out.append({"date": r["date"].isoformat(), "day": r["date"].day, "month": r["date"].month, "vara_sa": va[0], "vara_en": va[1],
                        "sunrise": _fmt(sr, tz), "sunset": _fmt(r["ss"], tz), "moonrise": _fmt(r["mr"], tz),
                        "tithi": {"number": ti + 1, "sa": ta, "en": te_, "paksha_en": "Shukla" if ti < 15 else "Krishna", "paksha_sa": "शुक्ल" if ti < 15 else "कृष्ण", "end": _fmt(te, tz)},
                        "nakshatra": {"sa": nk["sa"], "en": nk["en"], "end": _fmt(ne, tz)}, "yoga": {"sa": L.YOGA[yi % 27][0], "en": L.YOGA[yi % 27][1], "end": _fmt(ye, tz)},
                        "karana": {"sa": ka[0], "en": ka[1]}, "moon_rashi_sa": moon["sa"], "moon_rashi_en": moon["en"],
                        "amanta": {"sa": L.LUNAR_MONTH[mo["idx"]][0], "en": L.LUNAR_MONTH[mo["idx"]][1]}, "purnimanta": {"sa": L.LUNAR_MONTH[pm_idx][0], "en": L.LUNAR_MONTH[pm_idx][1]},
                        "adhika": mo["adhika"], "mark": {15: "Purnima", 30: "Amavasya", 11: "Ekadashi", 26: "Ekadashi"}.get(ti + 1),
                        "festivals": [x["name_en"] for x in fmap.get(r["date"].isoformat(), [])]})
        mm = [{"name_en": L.LUNAR_MONTH[m["idx"]][1], "name_sa": L.LUNAR_MONTH[m["idx"]][0], "adhika": m["adhika"],
               "start": _fmt(m["start"], tz), "end": _fmt(m["end"], tz)} for m in months if m["end"] > jd_from_dt(datetime.combine(d0, dtime(0, 0)).replace(tzinfo=tz)) and m["start"] < jd_from_dt(datetime.combine(d1, dtime(23, 59)).replace(tzinfo=tz))]
        return {"year": year, "timezone": tzname, "ayanamsa": amap[ay], "days": out, "festivals": fest, "sankranti": sank, "months": mm,
                "note": "Computed from astronomy: tithi, nakshatra and yoga at local sunrise; festivals by udaya-tithi / kala-vyapini rules. Regional and sectarian panchangs can differ by a day for some observances (marked 'also')."}
