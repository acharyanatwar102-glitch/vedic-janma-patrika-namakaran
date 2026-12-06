"""Traditional Jyotish themes, special conditions and customary remedies.

Everything here is cultural/traditional information composed from standard significations (karakatva) of planets and houses.
It is deliberately framed as 'themes' and 'areas for awareness', never as predictions of harm. Not scientific; not medical, legal or financial advice.
"""
DISCLAIMER = ("Traditional Jyotish themes are cultural and spiritual information, not scientific predictions. A chart shows tendencies and areas of "
              "emphasis, not fixed outcomes; effort, environment and upbringing matter far more. Nothing here is medical, legal or financial advice.")

PLANET = {
 "Sun": ("सूर्य", "vitality, confidence, authority, the father, leadership"),
 "Moon": ("चन्द्र", "mind, emotions, the mother, nourishment, public connection"),
 "Mars": ("मङ्गल", "energy, courage, drive, siblings, property"),
 "Mercury": ("बुध", "intellect, speech, learning, commerce, adaptability"),
 "Jupiter": ("गुरु", "wisdom, teachers, children, fortune, ethics"),
 "Venus": ("शुक्र", "affection, arts, comforts, relationships, harmony"),
 "Saturn": ("शनि", "discipline, duty, patience, perseverance, long-term work"),
 "Rahu": ("राहु", "ambition, the unconventional, foreign connections, sudden change"),
 "Ketu": ("केतु", "detachment, spirituality, research, intuition"),
}
HOUSE = {
 1: "self, body and personality", 2: "family, speech and resources", 3: "efforts, courage and siblings",
 4: "home, mother, comfort and early education", 5: "intelligence, creativity and children", 6: "service, daily routines and competition",
 7: "partnerships and cooperation", 8: "transformation, research and hidden matters", 9: "fortune, dharma and higher learning",
 10: "career, status and action", 11: "gains, networks and aspirations", 12: "rest, expenses, retreat and spirituality",
}
UPAYA = {  # day, colour, deity (customary), donation (customary), beeja mantra (Sanskrit, IAST)
 "Sun": ("Sunday", "red/orange", "Surya", "wheat, jaggery", "ॐ ह्रां ह्रीं ह्रौं सः सूर्याय नमः", "oṃ hrāṃ hrīṃ hrauṃ saḥ sūryāya namaḥ"),
 "Moon": ("Monday", "white", "Shiva / Chandra", "rice, milk, sugar", "ॐ श्रां श्रीं श्रौं सः चन्द्रमसे नमः", "oṃ śrāṃ śrīṃ śrauṃ saḥ candramase namaḥ"),
 "Mars": ("Tuesday", "red", "Hanuman / Kartikeya", "red lentils, jaggery", "ॐ क्रां क्रीं क्रौं सः भौमाय नमः", "oṃ krāṃ krīṃ krauṃ saḥ bhaumāya namaḥ"),
 "Mercury": ("Wednesday", "green", "Vishnu / Ganesha", "green gram (moong)", "ॐ ब्रां ब्रीं ब्रौं सः बुधाय नमः", "oṃ brāṃ brīṃ brauṃ saḥ budhāya namaḥ"),
 "Jupiter": ("Thursday", "yellow", "Vishnu / Dakshinamurti", "chana dal, turmeric", "ॐ ग्रां ग्रीं ग्रौं सः गुरवे नमः", "oṃ grāṃ grīṃ grauṃ saḥ gurave namaḥ"),
 "Venus": ("Friday", "white/pink", "Lakshmi", "rice, sugar, white cloth", "ॐ द्रां द्रीं द्रौं सः शुक्राय नमः", "oṃ drāṃ drīṃ drauṃ saḥ śukrāya namaḥ"),
 "Saturn": ("Saturday", "dark blue/black", "Hanuman / Shani", "sesame, black gram, oil", "ॐ प्रां प्रीं प्रौं सः शनैश्चराय नमः", "oṃ prāṃ prīṃ prauṃ saḥ śanaiścarāya namaḥ"),
 "Rahu": ("Saturday (varies)", "smoky blue", "Durga", "black gram", "ॐ भ्रां भ्रीं भ्रौं सः राहवे नमः", "oṃ bhrāṃ bhrīṃ bhrauṃ saḥ rāhave namaḥ"),
 "Ketu": ("Tuesday (varies)", "multicolour/grey", "Ganesha", "sesame, blankets", "ॐ स्रां स्रीं स्रौं सः केतवे नमः", "oṃ srāṃ srīṃ srauṃ saḥ ketave namaḥ"),
}
MANGAL_HOUSES = {1, 2, 4, 7, 8, 12}


def kaal_sarp(rahu_lon: float, seven_lons: list) -> bool:
    rel = [(l - rahu_lon) % 360.0 for l in seven_lons]
    return all(r < 180.0 for r in rel) or all(r >= 180.0 for r in rel)


def mangal(mars_house: int, mars_rashi: int, moon_rashi: int, mars_dignity) -> dict:
    from_moon = ((mars_rashi - moon_rashi) % 12) + 1
    return {"from_lagna": mars_house in MANGAL_HOUSES, "from_moon": from_moon in MANGAL_HOUSES,
            "house_from_lagna": mars_house, "house_from_moon": from_moon, "mars_dignity": mars_dignity}


def planet_reading(p: dict) -> dict:
    sa, themes = PLANET[p["name_en"]]
    r = [f"Themes of {themes} are expressed mainly through {HOUSE[p['house']]} (house {p['house']})."]
    tags = []
    d = p.get("dignity")
    if d == "exalted":
        r.append("In an exalted sign: traditionally regarded as strongly placed, so these themes come with ease."); tags.append("exalted")
    elif d == "own sign":
        r.append("In its own sign: traditionally regarded as comfortable and steady."); tags.append("own sign")
    elif d == "debilitated":
        r.append("In a debilitated sign: traditionally described as needing more effort and maturity before these themes flow; classical cancellation rules are not evaluated here."); tags.append("debilitated")
    if p.get("combust"):
        r.append("Close to the Sun (combust): traditionally thought to keep these themes less visible or more private."); tags.append("combust")
    if p.get("retrograde") and p["name_en"] not in ("Sun", "Moon", "Rahu", "Ketu"):
        r.append("Retrograde: traditionally associated with a more inward, reflective or slower expression."); tags.append("retrograde")
    return {"planet": p["name_en"], "planet_sa": sa, "house": p["house"], "rashi_en": p["rashi_en"], "rashi_sa": p["rashi_sa"], "tags": tags, "reading": " ".join(r)}


def remedies_for(names: list, reasons: dict, cap: int = 5) -> list:
    out = []
    for n in names:
        if n in reasons and n in UPAYA and not any(x["planet"] == n for x in out):
            day, colour, deity, don, mantra, iast = UPAYA[n]
            out.append({"planet": n, "planet_sa": PLANET[n][0], "reason": reasons[n], "day": day, "colour": colour, "deity": deity,
                        "donation": don, "mantra_sa": mantra, "mantra_iast": iast})
        if len(out) >= cap:
            break
    return out


def build(planets: list, houses: list, moon_rashi_ruler: str, moon_rashi: int) -> dict:
    by = {p["name_en"]: p for p in planets}
    readings = [planet_reading(p) for p in planets]
    lord = houses[0]["lord"]
    lh = houses[0].get("lord_house") or by[lord]["house"]
    lagna_lord = {"lord": lord, "lord_sa": PLANET[lord][0], "house": lh,
                  "reading": f"The Lagna lord {lord} sits in house {lh}: the person's core energy is traditionally directed toward {HOUSE[lh]}."}
    sev = [by[n]["longitude"] for n in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")]
    m = mangal(by["Mars"]["house"], by["Mars"]["rashi_number"], moon_rashi, by["Mars"].get("dignity"))
    ks = kaal_sarp(by["Rahu"]["longitude"], sev)
    gr = [n for n in ("Sun", "Moon") if by[n]["rashi_number"] in (by["Rahu"]["rashi_number"], by["Ketu"]["rashi_number"])]
    special = [
        {"key": "mangal", "title_en": "Mangal (Kuja) condition", "title_sa": "मङ्गल दोष", "present": m["from_lagna"] or m["from_moon"],
         "note": (f"Mars is in house {m['house_from_lagna']} from the Lagna and house {m['house_from_moon']} from the Moon. ")
                 + ("Some traditions note this mainly for marriage matching, decades later; many exclude certain houses, consider Mars in own/exalted sign as reduced, or do not consider it at all. Nothing needs to be decided now."
                    if (m["from_lagna"] or m["from_moon"]) else "Mars is not in the houses usually considered for this condition.")},
        {"key": "kaal_sarp", "title_en": "Kaal Sarp pattern", "title_sa": "कालसर्प योग", "present": ks,
         "note": ("All seven planets lie on one side of the Rahu-Ketu axis. This is a later, modern concept not found in the classical Parashara text, and opinions differ widely on its significance."
                  if ks else "The seven planets are not all on one side of the Rahu-Ketu axis.")},
        {"key": "grahan", "title_en": "Luminary with a node (Grahan)", "title_sa": "ग्रहण योग", "present": bool(gr),
         "note": (f"{' and '.join(gr)} shares a sign with Rahu or Ketu. Traditionally read as a theme of intensity around that luminary; many families simply recite the planet's mantra." if gr else "Neither Sun nor Moon shares a sign with Rahu or Ketu.")},
    ]
    reasons = {moon_rashi_ruler: "Moon-sign ruler", lord: "Lagna lord"}
    for p in planets:
        if "debilitated" in planet_reading(p)["tags"] or p.get("combust"):
            reasons.setdefault(p["name_en"], "debilitated or combust")
    order = [lord, moon_rashi_ruler] + [p["name_en"] for p in planets]
    return {"disclaimer": DISCLAIMER, "planets": readings, "lagna_lord": lagna_lord, "special": special,
            "remedies": remedies_for(order, reasons),
            "remedy_note": "Customary practices vary by family and region. For a newborn, parents or elders may recite the mantra, offer food to the needy, or visit a temple. No gemstone or expensive ritual is required."}
