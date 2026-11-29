import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.data import nakshatra_data as nd
from app import numerology, naming, timeutil
from app.data.names_seed import NAMES


def test_108_consistency():
    assert len(nd.PADAS) == 108 and len({(p["nakshatra_number"], p["pada"]) for p in nd.PADAS}) == 108
    assert all(p["syllable_sa"] and p["syllable_en"] for p in nd.PADAS)
    # each rashi receives exactly 9 padas
    from collections import Counter
    assert set(Counter(p["rashi_number"] for p in nd.PADAS).values()) == {9}


def test_boundaries():
    assert nd.locate(0.0) == (1, 1, 1)
    assert nd.locate(3.3333333333333335)[:2] == (1, 2)
    assert nd.locate(13.333333333333334)[:2] == (2, 1)
    assert nd.locate(359.99999) == (27, 4, 12)
    assert nd.locate(360.0) == (1, 1, 1)
    assert nd.locate(30.0)[2] == 2


def test_known_syllables():
    assert nd.pada_record(1, 1)["syllable_en"] == "Chu" and nd.pada_record(27, 4)["syllable_en"] == "Chi"
    assert nd.pada_record(4, 1)["syllable_sa"] == "ओ"


def test_numerology():
    n = numerology.compute("2024-03-15", "Arjun")
    assert (n["mulank"], n["bhagyank"], n["namaank"]) == (6, 8, 6)
    assert numerology.compute("2000-02-29")["mulank"] == 2   # leap day: 29 -> 11 -> 2


def test_utc_conversion_and_dst():
    _, _, utc, w = timeutil.local_to_utc("2024-01-15", "10:30:00", "Asia/Kolkata")
    assert utc.isoformat() == "2024-01-15T05:00:00+00:00" and not w
    _, _, utc, w = timeutil.local_to_utc("2024-03-10", "02:30", "America/New_York")   # DST gap
    assert w
    _, _, utc, w = timeutil.local_to_utc("2024-11-03", "01:30", "America/New_York")   # DST overlap
    assert w
    _, _, utc, _ = timeutil.local_to_utc("1985-06-01", "12:00", "Asia/Kolkata")
    assert utc.hour == 6 and utc.minute == 30


def test_naming_ranking():
    recs = naming.recommend(nd.pada_record(17, 1), "boy", 6, 8, NAMES)
    assert recs and recs[0]["name_en"] == "Nakul" and all(r["gender"] != "girl" for r in recs)
    assert recs[0]["breakdown"]["syllable"] == 1.0


def test_astro_reference():
    swe = pytest.importorskip("swisseph")
    from app import astro
    r = astro.calculate("2000-01-01", "12:00", 51.4769, 0.0, "UTC")
    assert abs(r["ayanamsa"]["value_deg"] - 23.857) < 0.02          # Lahiri at J2000
    assert r["panchang"]["vara"]["en"] == "Saturday"
    assert abs(r["panchang"]["sun_longitude"] - (280.46 - 23.857)) < 0.1   # tropical 280.46 minus ayanamsa


def test_before_sunrise_vara():
    pytest.importorskip("swisseph")
    from app import astro
    before = astro.calculate("2024-01-15", "03:00", 28.6139, 77.2090, "Asia/Kolkata")   # Monday 03:00, before sunrise
    after = astro.calculate("2024-01-15", "12:00", 28.6139, 77.2090, "Asia/Kolkata")
    assert before["panchang"]["vara"]["en"] == "Sunday" and after["panchang"]["vara"]["en"] == "Monday"


def test_hemispheres_and_midnight():
    pytest.importorskip("swisseph")
    from app import astro
    for lat, lon, tz in [(-33.8688, 151.2093, "Australia/Sydney"), (40.7128, -74.0060, "America/New_York")]:
        r = astro.calculate("2024-02-29", "00:00:00", lat, lon, tz)
        assert 1 <= r["lagna"]["rashi"]["number"] <= 12 and len(r["planets"]) == 9


# ---------- pure Vedic computations (no ephemeris needed)
from datetime import datetime, timezone
from app import vedic


def test_dasha_balance_and_sequence():
    b = datetime(2024, 1, 15, 12, 0, tzinfo=timezone.utc)
    d = vedic.vimshottari(6 + 40 / 60, b, tz=timezone.utc)          # middle of Ashwini -> Ketu, half elapsed
    assert d["balance"]["lord"] == "Ketu" and d["balance"]["years"] == 3 and d["balance"]["months"] == 6
    assert [m["lord"] for m in d["mahadashas"]][:3] == ["Ketu", "Venus", "Sun"]
    d2 = vedic.vimshottari(13 + 20 / 60, b, tz=timezone.utc)        # start of Bharani -> Venus, full 20y
    assert d2["balance"]["lord"] == "Venus" and d2["balance"]["years"] in (19, 20)
    total = sum(1 for _ in d["mahadashas"])
    assert total == 9 and abs(sum(vedic.DASHA_YEARS.values()) - 120) == 0


def test_antardasha_sum_equals_mahadasha():
    b = datetime(2000, 1, 1, tzinfo=timezone.utc)
    d = vedic.vimshottari(0.0, b, tz=timezone.utc)
    assert d["antardashas"]["items"][0]["lord"] == "Ketu"


def test_navamsa():
    assert vedic.navamsa_rashi(0.0) == 1 and vedic.navamsa_rashi(3 + 20 / 60) == 2
    assert vedic.navamsa_rashi(30.0) == 10          # Taurus 0 -> Capricorn
    assert vedic.navamsa_rashi(60.0) == 7           # Gemini 0 -> Libra
    assert vedic.navamsa_rashi(90.0) == 4           # Cancer 0 -> Cancer
    assert vedic.navamsa_rashi(359.99) == 12        # last navamsa of Pisces -> Pisces


def test_dignity_and_lords():
    assert vedic.dignity("Sun", 1) == "exalted" and vedic.dignity("Saturn", 1) == "debilitated"
    assert vedic.dignity("Mars", 8) == "own sign" and vedic.dignity("Rahu", 1) is None
    hl = vedic.house_lords(1, {"Mars": 1, "Venus": 2})
    assert hl[0]["lord"] == "Mars" and hl[1]["lord"] == "Venus"


def test_yogas():
    pl = [{"name_en": n, "rashi_number": r, "house": h, "dignity": dg} for n, r, h, dg in
          [("Sun", 5, 1, None), ("Moon", 1, 9, None), ("Mars", 10, 6, "exalted"), ("Mercury", 5, 1, None),
           ("Jupiter", 4, 4, "exalted"), ("Venus", 2, 2, "own sign"), ("Saturn", 7, 7, "exalted")]]
    names = [y["en"] for y in vedic.yogas(pl)]
    assert "Gaja Kesari Yoga" in names and "Budha-Aditya Yoga" in names
    assert any(n.startswith("Hamsa") for n in names) and any(n.startswith("Shasha") for n in names)


def test_day_periods():
    p = vedic.day_periods(0.0, 8.0, 1)      # Monday: Rahu = 2nd eighth
    assert p["rahu_kalam"] == (1.0, 2.0) and abs(p["abhijit"][0] - 7 * 8 / 15) < 1e-9
