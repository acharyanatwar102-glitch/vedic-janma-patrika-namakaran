"""FastAPI application for Vedic Janma Patrika & Namakaran AI."""
import logging, os, time
from collections import defaultdict, deque
from datetime import date as _date
from functools import lru_cache
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from . import db, naming, numerology
from .data import nakshatra_data as nd
from .data.sacred_seed import TEXTS

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("vjp")
app = FastAPI(title="Vedic Janma Patrika & Namakaran AI", version="1.0.0")

origins = [o.strip() for o in os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])

_hits: dict[str, deque] = defaultdict(deque)
LIMIT, WINDOW = int(os.environ.get("RATE_LIMIT_PER_MIN", "60")), 60.0


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "?").split(",")[0].strip()
    q, now = _hits[ip], time.time()
    while q and now - q[0] > WINDOW:
        q.popleft()
    if len(q) >= LIMIT and request.url.path != "/api/health":
        return JSONResponse({"detail": "Too many requests; please slow down."}, status_code=429)
    q.append(now)
    return await call_next(request)


class BirthInput(BaseModel):
    name: str | None = Field(None, max_length=80)
    gender: Literal["boy", "girl", "unisex"] = "unisex"
    date: str
    time: str
    time_exact: bool = True
    place: str | None = Field(None, max_length=200)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str | None = None
    tradition: Literal["north", "south", "east", "west"] = "north"
    calendar: Literal["amanta", "purnimanta"] | None = None
    numerology_system: Literal["chaldean", "pythagorean"] = "chaldean"
    ayanamsa: Literal["lahiri", "raman", "krishnamurti", "true_chitra", "yukteshwar", "fagan_bradley"] = "lahiri"
    node: Literal["mean", "true"] = "mean"
    sunrise_mode: Literal["standard", "hindu"] = "standard"
    weights: dict[str, float] | None = None
    save: bool = False

    @field_validator("date")
    @classmethod
    def _d(cls, v):
        d = _date.fromisoformat(v)
        if d.year < 1583 or d.year > 2100:
            raise ValueError("Date must be between 1583 and 2100 (Gregorian calendar)")
        return v

    @field_validator("time")
    @classmethod
    def _t(cls, v):
        parts = v.split(":")
        if len(parts) not in (2, 3) or not all(p.isdigit() for p in parts):
            raise ValueError("Time must be HH:MM or HH:MM:SS (24-hour)")
        h, m, s = int(parts[0]), int(parts[1]), int(parts[2]) if len(parts) == 3 else 0
        if not (0 <= h < 24 and 0 <= m < 60 and 0 <= s < 60):
            raise ValueError("Invalid time")
        return v


def _astro(b: BirthInput):
    try:
        from . import astro  # imported lazily so the API can start for non-astro routes
        return astro.calculate(b.date, b.time, b.latitude, b.longitude, b.timezone, b.tradition, b.calendar,
                              b.ayanamsa, b.node, b.sunrise_mode, b.time_exact)
    except ValueError as e:
        raise HTTPException(422, str(e))
    except Exception as e:  # HTTPException keeps CORS headers, so the browser can show the real reason
        log.exception("astro calculation failed")
        raise HTTPException(500, f"Calculation engine error: {type(e).__name__}: {e}")


@app.get("/api/health")
def health():
    engine = "ok"
    try:
        from . import astro
        engine = "ok (flags %s)" % astro.FLAGS
    except Exception as e:
        engine = f"ERROR: {type(e).__name__}: {e}"
    return {"status": "ok", "database": db.enabled(), "astro_engine": engine}


@app.get("/api/config")
def config():
    try:
        from . import astro
        ayanamsas = astro.available_ayanamsas()
    except Exception:
        ayanamsas = {"lahiri": "Lahiri (Chitra Paksha)"}
    return {"ayanamsas": ayanamsas, "ayanamsa": "Lahiri (Chitra Paksha)", "traditions": ["north", "south", "east", "west"],
            "chart_styles_implemented": ["north", "south"], "numerology_systems": list(numerology.SYSTEMS),
            "default_weights": naming.DEFAULT_WEIGHTS, "database": db.enabled()}


@app.get("/api/nakshatras")
def nakshatras():
    return nd.NAKSHATRAS


@app.get("/api/nakshatras/{nid}")
def nakshatra(nid: int):
    if not 1 <= nid <= 27:
        raise HTTPException(404, "Nakshatra must be 1-27")
    return nd.NAKSHATRAS[nid - 1]


@app.get("/api/nakshatras/{nid}/padas")
def padas(nid: int):
    if not 1 <= nid <= 27:
        raise HTTPException(404, "Nakshatra must be 1-27")
    return nd.PADAS[(nid - 1) * 4:(nid - 1) * 4 + 4]


@app.get("/api/padas")
def all_padas():
    return nd.PADAS


@app.get("/api/names/by-pada")
def names_by_pada(nakshatra: int = Query(ge=1, le=27), pada: int = Query(ge=1, le=4), gender: str = "unisex",
                  limit: int = Query(60, le=200)):
    rec = nd.pada_record(nakshatra, pada)
    return {"pada": rec, "names": naming.recommend(rec, gender if gender in ("boy", "girl", "unisex") else "unisex", 0, 0, db.load_names(), None, limit)}


@app.get("/api/numerology/name")
def numerology_name(name: str = Query(min_length=1, max_length=80), system: Literal["chaldean", "pythagorean"] = "chaldean"):
    comp, red = numerology.name_value(name, system)
    t = numerology.NUMBER_TRAITS.get(red)
    return {"name": name, "system": system, "compound": comp or None, "namaank": red or None,
            "planet": t[0] if t else None, "gemstone": t[2] if t else None, "colors": t[3] if t else None}


@app.get("/api/deities")
def deities():
    return [{"name_en": n["deity_en"], "name_sa": n["deity_sa"], "association_type": "nakshatra",
             "associated_nakshatra": n["en"], "artwork_key": None, "artwork_license": None,
             "verified": False} for n in nd.NAKSHATRAS]


@app.get("/api/sacred-texts")
def sacred_texts():
    return TEXTS


@app.get("/api/names/search")
def search_names(q: str = "", gender: str | None = None, syllable: str | None = None, limit: int = Query(50, le=200)):
    out = []
    for n in db.load_names():
        if q and q.lower() not in n["name_en"].lower() and q not in n["name_sa"] and q.lower() not in n["meaning"].lower():
            continue
        if gender and n["gender"] not in (gender, "unisex"):
            continue
        if syllable and not n["name_sa"].startswith(syllable):
            continue
        out.append(n)
    return out[:limit]


@app.post("/api/astro/calculate")
def astro_calculate(b: BirthInput):
    return _astro(b)


@app.get("/api/panchang/calculate")
def panchang_calculate(date: str, time: str = "06:00", latitude: float = 28.6139, longitude: float = 77.2090,
                       timezone: str | None = None, tradition: str = "north"):
    b = BirthInput(date=date, time=time, latitude=latitude, longitude=longitude, timezone=timezone, tradition=tradition)
    r = _astro(b)
    return {"input": r["input"], "ayanamsa": r["ayanamsa"], "panchang": r["panchang"]}


def _recommend(b: BirthInput, r: dict, limit=30):
    num = numerology.compute(b.date, b.name, b.numerology_system)
    recs = naming.recommend(r["moon"]["pada_record"], b.gender, num["mulank"], num["bhagyank"],
                            db.load_names(), b.weights, limit, b.numerology_system)
    return num, recs


@app.post("/api/naming/recommend")
def naming_recommend(b: BirthInput):
    r = _astro(b)
    num, recs = _recommend(b, r, 50)
    return {"janma_akshara": r["moon"]["janma_akshara"], "numerology": num, "names": recs}


DISCLAIMER = ("Traditional astrology and numerology are presented as cultural and spiritual information. "
              "They are not scientifically proven predictions. Name meanings and Sanskrit texts carry a verification status.")


@app.post("/api/patrika/generate")
def generate(b: BirthInput):
    r = _astro(b)
    try:
        num, recs = _recommend(b, r)
    except Exception as e:
        log.exception("naming failed")
        raise HTTPException(500, f"Naming engine error: {type(e).__name__}: {e}")
    out = {"astro": r, "numerology": num, "naming": recs, "sacred_texts": TEXTS, "disclaimer": DISCLAIMER,
           "child_name": b.name, "place": b.place, "gender": b.gender, "id": None, "delete_token": None}
    if b.save:
        if not db.enabled():
            raise HTTPException(503, "Saving is unavailable (no database configured).")
        out["id"], out["delete_token"] = db.save_patrika(b.model_dump(), r, recs, b.tradition, dict(out))
    return out


@app.get("/api/patrika/{pid}")
def get_patrika(pid: str):
    if not db.enabled():
        raise HTTPException(503, "No database configured.")
    try:
        r = db.get_patrika(pid)
    except Exception:
        raise HTTPException(404, "Not found")
    if not r:
        raise HTTPException(404, "Not found")
    return r


@app.delete("/api/patrika/{pid}")
def delete_patrika(pid: str, token: str):
    if not db.enabled() or not db.delete_patrika(pid, token):
        raise HTTPException(404, "Not found or wrong token")
    return {"deleted": True}


@lru_cache(maxsize=512)
def _geocode(q: str):
    ua = os.environ.get("NOMINATIM_USER_AGENT", "vedic-janma-patrika/1.0 (set NOMINATIM_USER_AGENT)")
    r = httpx.get("https://nominatim.openstreetmap.org/search", timeout=10, headers={"User-Agent": ua},
                  params={"q": q, "format": "jsonv2", "addressdetails": 1, "limit": 6})
    r.raise_for_status()
    return r.json()


@app.get("/api/geocode")
def geocode(q: str = Query(min_length=2, max_length=120)):
    """Place search via OpenStreetMap Nominatim (max ~1 req/sec, attribution '(c) OpenStreetMap contributors' required)."""
    from .timeutil import resolve_timezone
    try:
        rows = _geocode(q.strip().lower())
    except Exception:
        raise HTTPException(502, "Geocoding service unavailable; enter latitude/longitude manually.")
    out = []
    for x in rows:
        la, lo = float(x["lat"]), float(x["lon"])
        a = x.get("address", {})
        out.append({"display_name": x["display_name"], "latitude": la, "longitude": lo,
                    "city": a.get("city") or a.get("town") or a.get("village") or a.get("county"),
                    "state": a.get("state"), "country": a.get("country"), "timezone": resolve_timezone(la, lo)})
    return out
