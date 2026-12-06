# Calculation methodology
- Engine: Swiss Ephemeris (pyswisseph), `FLG_SWIEPH | FLG_SIDEREAL | FLG_SPEED`, `SIDM_LAHIRI` (Chitra Paksha). Tropical and sidereal values are never mixed.
- Time: local civil time -> UTC via IANA tzdata (historical offsets). DST gaps/overlaps produce a visible warning.
- Rahu = Mean Node; Ketu = Rahu + 180°.
- Lagna: sidereal ascendant (`houses_ex`, whole-sign houses).
- Nakshatra 13°20′ (800′), Pada 3°20′ (200′), integer arc-minute arithmetic.
- Tithi = floor(elongation/12°); Karana = half-tithi; Yoga = floor((Sun+Moon)/13°20′). Start/end by bisection (sub-second).
- Vara: weekday of the Vedic day, which starts at local sunrise (births before sunrise belong to the previous weekday). Sunrise/sunset use the upper limb with standard refraction.
- Lunar month: sidereal Sun's rashi at the preceding new moon names the Amanta month; Purnimanta advances the name in Krishna paksha. Adhika/Kshaya not handled.
- Numerology: Mulank = reduced day; Bhagyank = reduced digit-sum of full date; Namaank = Chaldean (default) or Pythagorean letter table on the Latin name. Systems are labelled in the output and never mixed.
- Naming score = (0.55·syllable + 0.20·numerology + 0.15·gender + 0.10·verified)/Σweights. Syllable: 1.0 same akshara (inherent 'a' treated as 'aa'), 0.6 other pada of same nakshatra, 0.35 same consonant. Numerology gives 1.0 if Namaank equals Mulank/Bhagyank, else a neutral 0.5 (no "bad number" penalties).

## Advanced features (v2)
- Ayanamsa options: Lahiri (default), Raman, Krishnamurti, True Chitra Paksha, Yukteshwar, Fagan/Bradley (Swiss Ephemeris sidereal modes). Rahu/Ketu: mean node (default) or true node.
- Sunrise definition: "standard" = upper limb with refraction; "hindu" = disc centre, no refraction (Swiss Ephemeris BIT_HINDU_RISING). The two differ by roughly 1-2 minutes and can move Vara/Rahu Kalam boundaries.
- Vimshottari dasha: Moon nakshatra lord, balance = lord-years x unelapsed fraction of the nakshatra, 120-year cycle, year = 365.25 days.
- Navamsa (D9): each sign split into 9 parts of 3°20′; fire signs start from Aries, earth from Capricorn, air from Libra, water from Cancer.
- Dignity: exaltation, debilitation and own-sign tables (Rahu/Ketu excluded). Yogas checked: Gaja Kesari, Budha-Aditya, Chandra-Mangala, Pancha Mahapurusha.
- Daily periods: Rahu Kalam, Yamaganda, Gulika (eighth-parts of sunrise-to-sunset), Abhijit (8th of 15 parts).
- Boundary check: minutes since/until the Moon pada and Lagna sign last/next changed, with a warning inside 10 minutes.

## v3 additions
- Divisional charts (Parashara rules): D2 Hora (odd sign: Sun then Moon; even: Moon then Sun), D3 (sign, 5th, 9th), D4 (1st, 4th, 7th, 10th), D7 (odd from the sign, even from the 7th), D9, D10 (odd from the sign, even from the 9th), D12 (from the sign).
- Chara Karakas: seven-planet scheme, ranked by degree within sign.
- Aspects: all planets 7th; Mars 4/8; Jupiter 5/9; Saturn 3/10 (whole-sign houses). Combustion orbs: Moon 12, Mars 17, Mercury 14 (12 retro), Jupiter 11, Venus 10 (8 retro), Saturn 15.
- Hora: 12 unequal day parts and 12 night parts, Chaldean order Sun-Venus-Mercury-Moon-Saturn-Jupiter-Mars, starting with the weekday lord. Ishta Kala: ghati and pala since sunrise.
- Mool nakshatras: Ashwini, Ashlesha, Magha, Jyeshtha, Mula, Revati (cultural note only). Namakaran dates: +10, +11, +12 days with tithi and nakshatra at local sunrise.
- Birth time helper scans a window minute by minute (2-minute steps) for changes of Lagna and Moon pada.

## Yearly Panchang (v10)
- Tithi, nakshatra and yoga boundaries are exact crossings of the Moon-Sun elongation (12 degrees), Moon longitude (13 deg 20 min) and Sun+Moon sum (13 deg 20 min), found by bisection.
- Lunar months run new moon to new moon (Amanta); the month name comes from the sidereal Sun sign at the starting new moon; a month whose start and end new moons fall in the same sign has no sankranti and is Adhika.
- Festivals follow docs/FESTIVAL_RULES.md. When a tithi overlaps two days, the day with the larger overlap with the required part of the day wins; a strong overlap on the other day is reported as "also".
