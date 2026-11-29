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
