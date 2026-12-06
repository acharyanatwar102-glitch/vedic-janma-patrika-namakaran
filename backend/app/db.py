"""Optional PostgreSQL (Neon) access. If DATABASE_URL is unset the API still works, minus saving."""
import json, os, secrets, hashlib
from functools import lru_cache

DATABASE_URL = os.environ.get("DATABASE_URL", "")


def enabled() -> bool:
    return bool(DATABASE_URL)


def _conn():
    import psycopg
    return psycopg.connect(DATABASE_URL, connect_timeout=10)


@lru_cache(maxsize=1)
def load_names():
    """Bundled seed names, merged with any extra/updated rows from the database (database wins on duplicates)."""
    from .data.names_seed import NAMES
    merged = {(n["name_en"], n["name_sa"]): n for n in NAMES}
    if enabled():
        try:
            with _conn() as c, c.cursor() as cur:
                cur.execute("SELECT name_en,name_sa,gender,meaning,sanskrit_root,origin,regional_language,source_reference,verified FROM baby_names")
                keys = ["name_en", "name_sa", "gender", "meaning", "sanskrit_root", "origin", "regional_language", "source_reference", "verified"]
                for r in cur.fetchall():
                    d = dict(zip(keys, r))
                    merged[(d["name_en"], d["name_sa"])] = d
        except Exception:
            pass
    return list(merged.values())


def save_patrika(inp: dict, astro: dict, naming: list, tradition: str, full: dict) -> tuple[str, str]:
    token = secrets.token_urlsafe(24)
    th = hashlib.sha256(token.encode()).hexdigest()
    with _conn() as c, c.cursor() as cur:
        cur.execute(
            """INSERT INTO generated_patrikas (child_name,birth_datetime_local,birth_datetime_utc,timezone,latitude,longitude,
               birthplace,gender,region,tradition,ayanamsa,panchang_json,planetary_positions_json,kundli_json,
               naming_recommendations_json,delete_token_hash,full_report_json)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
            (inp.get("name"), astro["input"]["local"], astro["input"]["utc"], astro["input"]["timezone"],
             inp["latitude"], inp["longitude"], inp.get("place"), inp["gender"], inp["tradition"], tradition,
             astro["ayanamsa"]["value_deg"], json.dumps(astro["panchang"]), json.dumps(astro["planets"]),
             json.dumps(astro["kundli"]), json.dumps(naming), th, json.dumps(full)))
        pid = cur.fetchone()[0]
    return str(pid), token


def get_patrika(pid: str):
    with _conn() as c, c.cursor() as cur:
        cur.execute("SELECT full_report_json FROM generated_patrikas WHERE id=%s", (pid,))
        r = cur.fetchone()
    return r[0] if r else None


def delete_patrika(pid: str, token: str) -> bool:
    th = hashlib.sha256(token.encode()).hexdigest()
    with _conn() as c, c.cursor() as cur:
        cur.execute("DELETE FROM generated_patrikas WHERE id=%s AND delete_token_hash=%s", (pid, th))
        return cur.rowcount > 0
