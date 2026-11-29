"""Numerology engine. Systems are kept separate and always labelled in output."""
CHALDEAN = {**dict.fromkeys("AIJQY", 1), **dict.fromkeys("BKR", 2), **dict.fromkeys("CGLS", 3),
            **dict.fromkeys("DMT", 4), **dict.fromkeys("EHNX", 5), **dict.fromkeys("UVW", 6),
            **dict.fromkeys("OZ", 7), **dict.fromkeys("FP", 8)}
PYTHAGOREAN = {c: (i % 9) + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
SYSTEMS = {"chaldean": CHALDEAN, "pythagorean": PYTHAGOREAN}

# Traditional (cultural) associations; not predictions.
NUMBER_TRAITS = {
    1: ("Sun", "सूर्य", "Ruby (Manikya)", ["Red", "Gold", "Orange"]),
    2: ("Moon", "चन्द्र", "Pearl (Moti)", ["White", "Cream"]),
    3: ("Jupiter", "गुरु", "Yellow Sapphire (Pukhraj)", ["Yellow", "Saffron"]),
    4: ("Rahu", "राहु", "Hessonite (Gomed)", ["Smoky blue", "Grey"]),
    5: ("Mercury", "बुध", "Emerald (Panna)", ["Green"]),
    6: ("Venus", "शुक्र", "Diamond / White Sapphire", ["White", "Pink"]),
    7: ("Ketu", "केतु", "Cat's Eye (Lehsunia)", ["Light multicolour"]),
    8: ("Saturn", "शनि", "Blue Sapphire (Neelam)", ["Dark blue", "Black"]),
    9: ("Mars", "मङ्गल", "Red Coral (Moonga)", ["Red", "Maroon"]),
}


def reduce_digit(n: int) -> int:
    n = abs(int(n))
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n


def name_value(name: str, system: str = "chaldean") -> tuple[int, int]:
    """Return (compound_total, reduced) for the Latin letters of `name`."""
    table = SYSTEMS[system]
    total = sum(table.get(c, 0) for c in name.upper())
    return total, (reduce_digit(total) if total else 0)


def compute(date_str: str, name: str | None = None, system: str = "chaldean") -> dict:
    y, m, d = (int(x) for x in date_str.split("-"))
    mulank = reduce_digit(d)
    bhagyank = reduce_digit(sum(int(c) for c in f"{d}{m}{y}"))
    out = {"system": system,
           "methods": {"mulank": "Reduced day of month (Vedic/Indian)", "bhagyank": "Reduced sum of all digits of birth date (Vedic/Indian)",
                       "namaank": f"{system.title()} letter table on Latin transliteration of the name"},
           "mulank": mulank, "bhagyank": bhagyank, "namaank": None, "namaank_compound": None}
    if name and name.strip():
        comp, red = name_value(name, system)
        out["namaank"], out["namaank_compound"] = red or None, comp or None
    nums = [n for n in (mulank, bhagyank, out["namaank"]) if n]
    out["lucky_numbers"] = sorted(set(nums))
    traits = {}
    for n in set(nums):
        p, p_sa, gem, colors = NUMBER_TRAITS[n]
        traits[str(n)] = {"planet": p, "planet_sa": p_sa, "gemstone": gem, "colors": colors}
    out["traits"] = traits
    out["note"] = "Traditional cultural associations only; not scientific predictions. Consult a qualified person before wearing gemstones."
    return out
