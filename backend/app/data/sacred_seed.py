"""Sacred text starter set for database seeding, derived from data/library.py (single source of truth)."""
from .library import LIBRARY

TEXTS = [{"content_type": x["category"].lower(), "nakshatra": None, "deity": x.get("deity"), "text_sa": x["text_sa"],
          "transliteration": x["iast"], "meaning_en": x["meaning"], "source_reference": x["source"], "verified": x["verified"]}
         for x in LIBRARY]
