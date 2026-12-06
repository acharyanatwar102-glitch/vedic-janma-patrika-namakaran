"""Transparent, configurable baby-name ranking."""
from .data import nakshatra_data as nd

DEFAULT_WEIGHTS = {"syllable": 0.55, "numerology": 0.20, "gender": 0.15, "verified": 0.10}
_MATRA_RANGE = set(chr(c) for c in range(0x093E, 0x094D)) | {"\u0901", "\u0902", "\u0903", "\u093C"}


def first_akshara(sa: str):
    """(base, vowel) of the first Devanagari akshara. Inherent 'a' is treated as long 'aa' (traditional Ra/ra match)."""
    s = (sa or "").strip()
    if not s:
        return None
    base, i, vowel = s[0], 1, ""
    while i < len(s) and s[i] in _MATRA_RANGE:
        if "\u093E" <= s[i] <= "\u094C":
            vowel = s[i]
        i += 1
    if "\u0904" <= base <= "\u0914":
        return (base, "")
    return (base, vowel or "\u093E")


def _key(syl_sa: str):
    return first_akshara(syl_sa)


_LONG = {"\u093F": "\u0940", "\u0941": "\u0942"}                       # short -> long vowel signs
_RETRO = {"ड": "द", "ट": "त", "ठ": "थ", "ढ": "ध", "ण": "न", "इ": "ई", "उ": "ऊ"}   # retroflex -> dental; short -> long independent vowels


def _family(k):
    """Sound family: vowel length and retroflex/dental differences ignored."""
    return (_RETRO.get(k[0], k[0]), _LONG.get(k[1], k[1]))


def syllable_score(name_sa: str, rec: dict) -> tuple[float, str]:
    k = first_akshara(name_sa)
    if not k:
        return 0.0, "no Devanagari form"
    target = _key(rec["syllable_sa"])
    if k == target:
        return 1.0, "starts with the Janma Akshara"
    if (k[0], _LONG.get(k[1], k[1])) == (target[0], _LONG.get(target[1], target[1])):
        return 0.9, "same syllable, vowel length differs (commonly treated as equivalent)"
    if _family(k) == _family(target):
        return 0.75, "same sound family (dental/retroflex or short/long vowel); confirm with your priest"
    for p in range(1, 5):
        if _family(k) == _family(_key(nd.pada_record(rec["nakshatra_number"], p)["syllable_sa"])):
            return 0.55, "starts with another pada syllable of the same Nakshatra"
    if _RETRO.get(k[0], k[0]) == _RETRO.get(target[0], target[0]):
        return 0.35, "same starting consonant, different vowel"
    return 0.0, "no syllable match"


def gender_score(requested: str, name_gender: str):
    if requested == "unisex":
        return 1.0
    if name_gender == requested:
        return 1.0
    if name_gender == "unisex":
        return 0.8
    return None  # excluded


def numerology_score(namaank, mulank, bhagyank):
    if not namaank:
        return 0.5, "name number not available"
    if namaank in (mulank, bhagyank):
        return 1.0, "name number equals Mulank/Bhagyank"
    return 0.5, "neutral (no penalty applied to other numbers)"


def recommend(pada_rec: dict, gender: str, mulank: int, bhagyank: int, names: list[dict],
              weights: dict | None = None, limit: int = 30, system: str = "chaldean"):
    from .numerology import name_value
    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    tot = sum(w.values()) or 1.0
    out = []
    for n in names:
        g = gender_score(gender, n["gender"])
        if g is None:
            continue
        s, s_why = syllable_score(n["name_sa"], pada_rec)
        if s == 0.0:
            continue
        namaank = name_value(n["name_en"], system)[1] or None
        nu, nu_why = numerology_score(namaank, mulank, bhagyank)
        v = 1.0 if n.get("verified") else 0.0
        score = (w["syllable"] * s + w["numerology"] * nu + w["gender"] * g + w["verified"] * v) / tot
        out.append({**n, "namaank": namaank, "numerology_method": system, "score": round(score, 4),
                    "breakdown": {"syllable": s, "numerology": nu, "gender": g, "verified": v},
                    "explanation": f"{s_why}; {nu_why}; gender category '{n['gender']}'"
                                   + ("" if v else "; meaning not yet expert-verified"),
                    "nakshatra_match": pada_rec["nakshatra_en"], "pada_match": pada_rec["pada"]})
    out.sort(key=lambda x: (-x["score"], x["name_en"]))
    return out[:limit]
