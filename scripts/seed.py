"""Seed Neon/PostgreSQL. Usage:  DATABASE_URL=... python scripts/seed.py   (run from repo root)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import psycopg
from app.data import nakshatra_data as nd
from app.data.names_seed import NAMES
from app.data.sacred_seed import TEXTS

url = os.environ.get("DATABASE_URL")
if not url:
    sys.exit("Set DATABASE_URL first (see docs/DEPLOYMENT.md)")
with psycopg.connect(url) as c, c.cursor() as cur:
    cur.execute(open(os.path.join(os.path.dirname(__file__), "..", "database", "schema.sql"), encoding="utf8").read())
    for p in nd.PADAS:
        cur.execute("""INSERT INTO nakshatra_padas (nakshatra_number,nakshatra_en,nakshatra_sa,pada,syllable_en,syllable_sa,
            rashi_en,rashi_sa,deity_name_en,deity_name_sa,gana,nadi,yoni,varna,source_reference,verified)
            VALUES (%(nakshatra_number)s,%(nakshatra_en)s,%(nakshatra_sa)s,%(pada)s,%(syllable_en)s,%(syllable_sa)s,%(rashi_en)s,
            %(rashi_sa)s,%(deity_en)s,%(deity_sa)s,%(gana)s,%(nadi)s,%(yoni)s,%(varna)s,%(source_reference)s,%(verified)s)
            ON CONFLICT (nakshatra_number,pada) DO NOTHING""", p)
    for n in NAMES:
        cur.execute("""INSERT INTO baby_names (name_en,name_sa,gender,meaning,sanskrit_root,origin,regional_language,source_reference,verified)
            VALUES (%(name_en)s,%(name_sa)s,%(gender)s,%(meaning)s,%(sanskrit_root)s,%(origin)s,%(regional_language)s,%(source_reference)s,%(verified)s)
            ON CONFLICT (name_en,name_sa) DO NOTHING""", n)
    cur.execute("DELETE FROM sacred_texts"); cur.execute("DELETE FROM deities")
    for t in TEXTS:
        cur.execute("""INSERT INTO sacred_texts (content_type,nakshatra,deity,text_sa,transliteration,meaning_en,source_reference,verified)
            VALUES (%(content_type)s,%(nakshatra)s,%(deity)s,%(text_sa)s,%(transliteration)s,%(meaning_en)s,%(source_reference)s,%(verified)s)""", t)
    for n in nd.NAKSHATRAS:
        cur.execute("INSERT INTO deities (name_en,name_sa,association_type,associated_nakshatra,verified) VALUES (%s,%s,'nakshatra',%s,false)",
                    (n["deity_en"], n["deity_sa"], n["en"]))
    for tbl in ("nakshatra_padas", "baby_names", "sacred_texts", "deities"):
        cur.execute(f"SELECT count(*) FROM {tbl}"); print(tbl, cur.fetchone()[0])
print("Seed complete.")
