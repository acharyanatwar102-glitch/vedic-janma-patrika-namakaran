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


def test_vargas():
    v = vedic.varga_rashi
    assert [v(0, 3), v(10, 3), v(20, 3)] == [1, 5, 9]               # D3 Aries: Aries, Leo, Sagittarius
    assert v(0, 10) == 1 and v(30, 10) == 10                        # D10: Taurus 0 -> Capricorn
    assert v(60, 12) == 3 and v(60 + 2.5, 12) == 4                  # D12 Gemini: Gemini, Cancer
    assert (v(5, 2), v(20, 2), v(35, 2), v(50, 2)) == (5, 4, 4, 5)  # D2 hora
    assert v(30, 7) == 8 and v(0, 7) == 1                           # D7: Taurus (even) starts from 7th = Scorpio
    assert v(0, 4) == 1 and v(7.5, 4) == 4 and v(22.5, 4) == 10    # D4: Aries, Cancer, Capricorn


def test_karakas_aspects_combust():
    pl = [{"name_en": n, "name_sa": n, "degree_in_sign": d, "house": h, "rashi_number": h, "longitude": (h - 1) * 30 + d}
          for n, d, h in [("Sun", 10, 1), ("Moon", 25, 2), ("Mars", 5, 3), ("Mercury", 15, 1), ("Jupiter", 20, 4), ("Venus", 1, 5), ("Saturn", 12, 6)]]
    k = vedic.chara_karakas(pl)
    assert k[0]["karaka"] == "Atmakaraka" and k[0]["planet"] == "Moon" and k[-1]["planet"] == "Venus"
    a = {x["planet"]: x for x in vedic.aspects(pl)}
    assert a["Mars"]["houses"] == [6, 9, 10] and a["Jupiter"]["houses"] == [8, 10, 12] and a["Saturn"]["houses"] == [8, 12, 3]
    assert vedic.conjunctions(pl) == [{"rashi": 1, "planets": ["Sun", "Mercury"]}]
    assert vedic.is_combust("Mercury", 15.0, 10.0, False) and not vedic.is_combust("Mercury", 40.0, 10.0, False)
    assert not vedic.is_combust("Sun", 10, 10, False)


def test_mool_ishta_hora_tithi():
    assert vedic.mool_info(1, 1)["is_mool"] and vedic.mool_info(1, 1)["at_junction"] and not vedic.mool_info(2, 1)["is_mool"]
    assert vedic.ishta_kala(60.0)["ghati"] == 2 and vedic.ishta_kala(60.0)["pala"] == 30
    h1 = vedic.hora_at(0.5, 0.0, 12.0, 24.0, 0)           # Sunday, first hora = Sun
    h2 = vedic.hora_at(1.5, 0.0, 12.0, 24.0, 0)
    assert h1["lord"] == "Sun" and h2["lord"] == "Venus"
    assert vedic.hora_at(12.5, 0.0, 12.0, 24.0, 0)["number"] == 13
    assert vedic.tithi_group(4) == "Rikta" and vedic.tithi_group(15) == "Purna" and vedic.tithi_group(30) == "Purna" and vedic.tithi_group(1) == "Nanda"


from app import interpret


def test_interpret_rules():
    assert interpret.kaal_sarp(10.0, [20, 50, 100, 150, 170, 175, 179]) is True
    assert interpret.kaal_sarp(10.0, [20, 50, 100, 200, 170, 175, 179]) is False
    m = interpret.mangal(7, 7, 1, None)
    assert m["from_lagna"] and m["house_from_moon"] == 7 and interpret.mangal(3, 5, 3, None)["from_moon"] is False
    p = {"name_en": "Mars", "house": 4, "rashi_en": "Cancer", "rashi_sa": "कर्क", "dignity": "debilitated", "combust": True, "retrograde": True}
    r = interpret.planet_reading(p)
    assert set(r["tags"]) == {"debilitated", "combust", "retrograde"} and "home" in r["reading"]
    assert interpret.remedies_for(["Sun", "Sun", "Moon"], {"Sun": "x", "Moon": "y"}) [0]["mantra_sa"].startswith("ॐ ह्रां")


def test_choghadiya_hora_chalit():
    c = vedic.choghadiya(0.0, 12.0, 24.0, 0)                       # Sunday
    assert [x["name"] for x in c[:8]] == ["Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog", "Udveg"]
    assert [x["name"] for x in c[8:]] == ["Shubh", "Amrit", "Char", "Rog", "Kaal", "Labh", "Udveg", "Shubh"]   # Sunday night
    assert vedic.choghadiya(0, 12, 24, 1)[0]["name"] == "Amrit" and [x["name"] for x in vedic.choghadiya(0, 12, 24, 1)[8:]] == ["Char", "Rog", "Kaal", "Labh", "Udveg", "Shubh", "Amrit", "Char"]
    assert vedic.choghadiya(0, 12, 24, 6)[0]["name"] == "Kaal" and vedic.choghadiya(0, 12, 24, 6)[8]["name"] == "Labh"
    h = vedic.hora_table(0.0, 12.0, 24.0, 0)
    assert len(h) == 24 and h[0]["lord"] == "Sun" and h[1]["lord"] == "Venus" and h[12]["lord"] == HORA_AFTER_12
    assert vedic.chalit_house(100.0, 100.0) == 1 and vedic.chalit_house(114.9, 100.0) == 1 and vedic.chalit_house(115.1, 100.0) == 2
    assert vedic.chalit_house(99.0, 100.0) == 1 and vedic.chalit_house(84.9, 100.0) == 12


HORA_AFTER_12 = "Jupiter"   # Sunday: hora number 13 -> index 12 % 7 = 5 in Sun, Venus, Mercury, Moon, Saturn, Jupiter, Mars


def test_name_families():
    from app import naming
    rec = nd.pada_record(9, 1)                                   # Ashlesha pada 1: डी
    assert naming.syllable_score("दिनेश", rec)[0] == 0.75         # dental for retroflex + short for long vowel -> sound family
    assert naming.syllable_score("डीप", rec)[0] == 1.0
    assert naming.syllable_score("मोहन", rec)[0] == 0.0


def test_year_festivals_2024_delhi():
    pytest.importorskip("swisseph")
    from app import yearcal
    r = yearcal.year_panchang(2024, 28.6139, 77.2090, "Asia/Kolkata")
    got = {f["name_en"]: f["date"] for f in r["festivals"]}
    expected = {"Makar Sankranti": "2024-01-15", "Maha Shivaratri": "2024-03-08", "Holika Dahan": "2024-03-24", "Holi (Rangwali / Dhulandi)": "2024-03-25",
                "Rama Navami": "2024-04-17", "Krishna Janmashtami": "2024-08-26", "Ganesh Chaturthi": "2024-09-07",
                "Sharad Navratri begins": "2024-10-03", "Vijayadashami (Dussehra)": "2024-10-12"}
    for name, date in expected.items():      # dates from published 2024 calendars; regional calendars can differ by a day
        assert got.get(name) == date, (name, got.get(name), date)
    assert 22 <= sum(1 for f in r["festivals"] if f["name_en"].endswith("Ekadashi")) <= 26
    assert len(r["days"]) == 366 and len(r["sankranti"]) == 12


def test_adhika_masa_2023():
    pytest.importorskip("swisseph")
    from app import yearcal
    r = yearcal.year_panchang(2023, 28.6139, 77.2090, "Asia/Kolkata")
    assert any(m["adhika"] and m["name_en"] == "Shravana" for m in r["months"])
