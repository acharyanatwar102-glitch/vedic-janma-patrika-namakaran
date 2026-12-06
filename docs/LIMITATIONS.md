# Honest status & limitations (read first)

## What was tested when this ZIP was built
- Pure-Python logic: 108-record Nakshatra/Pada table consistency, nakshatra/pada/rashi boundaries, numerology, naming ranking, UTC/DST conversion. **6 tests passed.**
- All Python files compile.

## NOT tested (the build sandbox had no internet)
- Swiss Ephemeris calculations (`pyswisseph` could not be installed): planetary positions, ayanamsa, Lagna, Tithi/Yoga/Karana start-end times, sunrise/moonrise. Three tests in `backend/tests/test_core.py` cover these (J2000 ayanamsa, Vara before/after sunrise, both hemispheres) and **run only where pyswisseph is installed — run `pytest` yourself first.**
- The React frontend (`npm install`, `npm run build`), the FastAPI server, database seed script, and PDF/PNG export were written but **never executed**. Expect small fixes on first run.
- `rise_trans` call signature follows pyswisseph 2.10.x; if your version differs, sunrise/moonrise return `null` and the report still renders.

## Not implemented / partial
- East Indian chart layout (falls back to North). Regional traditions change calendar convention (Purnimanta/Amanta) and chart style only.
- Adhika/Kshaya masa, regional solar-month day counts, Varna, Moon-phase edge cases for polar latitudes.
- Deity artwork (no licensed art bundled; a decorative symbol is shown). Nakshatra-specific mantras/Gayatri are NOT included because they could not be verified.
- Names: 84 starter names, not 500. All `verified=false` until checked against a lexicon. Devanagari names use the Latin spelling for Namaank.
- PDF export is image-based (each A4 page is rendered then placed in the PDF): Devanagari renders correctly, but text is not selectable.
- Backend uses psycopg directly (no SQLAlchemy); no user accounts (one-time reports + optional saved link with delete key).
- Nakshatra syllable table follows the common traditional table; regional variants exist (Shravana, Ardra, etc.) and need expert review.
- Dates restricted to 1583–2100 (Gregorian). Without Swiss Ephemeris data files the built-in Moshier ephemeris is used (~1 arc-second planets; fine for Panchang, so boundary cases within seconds of a change may differ from other software).

## Vercel-specific risks (not verified in the build sandbox)
- The Python function bundles pyswisseph, timezonefinder (+numpy/h3) and psycopg. If Vercel reports it exceeds 250 MB, or cannot install pyswisseph, send the build log.
- Free (Hobby) plans have function time limits and are for personal, non-commercial use; cold starts add a few seconds.
- In-memory rate limiting is per function instance, so it is only a light safeguard.

## v2 additions: what is and is not verified
- Unit-tested offline (passed): dasha balance/sequence, navamsa mapping, dignity, yoga rules, house lords, daily-period arithmetic.
- NOT run anywhere yet: the rewritten ephemeris engine (ayanamsa/node/sunrise options, boundary check), new API routes, and the new React pages. Treat the first deployment as a test.
- "100% accurate" cannot be guaranteed; see docs/VALIDATION.md. Names: 219 starter names; about 14 of 108 padas still have no names.
- Not included: Ashtakoota (Kundli Milan), divisional charts other than D9, Shadbala, deity artwork, nakshatra-specific mantras.

## v3: content status
- Sacred Library (24 texts) and Graha stotras (9) were assembled from standard published readings, NOT scholar-verified. Every entry is marked "scholar review pending", except Manusmriti 2.30 which was checked against the Ganganatha Jha edition. Have a priest or Sanskrit scholar review before ritual use.
- Not implemented: Ashtakoota matching, Ashtakavarga, Shadbala, divisional charts beyond D2-D12, nakshatra-specific mantras, deity artwork, transits (Gochar), Sade Sati.
- New pure-Python logic (vargas, karakas, aspects, combustion, hora, mool) is unit-tested; the ephemeris-dependent wiring, API routes and React pages have not been run.

## v5: effects, special conditions and remedies
- "Planet themes" are composed from standard significations of each planet and house plus dignity, combustion and retrograde status. They are tendencies in traditional language, not predictions, and are not individually scholar-reviewed.
- Special conditions computed: Mangal (Mars in houses 1, 2, 4, 7, 8, 12 from Lagna and Moon; cancellation rules not evaluated), Kaal Sarp pattern (a modern concept not in classical Parashara), Sun/Moon with a node, Mool nakshatra. Neecha Bhanga, Sade Sati, Pitra dosha and gemstone advice are intentionally not included.
- Remedies are customary and gentle (mantra, charity, temple visit); mantras and donation lists vary by tradition and are marked scholar review pending.

## v6: documents, month Panchang, accuracy tools
- New: Monthly Panchang (PDF), Document studio (Namakaran invitation, naming certificate, birth announcement; A5 PDF/PNG), page chooser for report export, recent reports on this device, ayanamsa comparison table, engine self-test.
- Monthly values are those at local sunrise. Observance dates (e.g. Ekadashi vrata, festivals) follow extra rules and are NOT computed; only the tithi at sunrise is marked.
- The self-test compares against standard J2000 reference values with tolerances; it detects a broken install or wrong mode, not small differences between software. Reference values were not independently re-verified here.
- Not run: the new React pages, PDF export of the new documents, and the real Swiss Ephemeris wiring (only the app logic was exercised against a stand-in ephemeris).

## v7: accuracy and options
- Adhika masa is now detected (a lunar month containing no sankranti is labelled Adhika; it takes the name of the following month). Kshaya masa is flagged in the data but not named separately.
- Births before 1970 show a warning, because historical time-zone rules (tzdata) can be approximate.
- Bhava Chalit is the equal-house variant (Lagna degree in the middle of house 1). Sripati/Placidus chalit are not implemented.
- Name matching treats short/long vowels (0.9) and dental/retroflex pairs (0.75) as related sound families, so more names appear; confirm with a priest which spellings your family accepts. 273 starter names; about 28 of 108 padas (unusual syllables such as Gha, Ṅa, Chha, Khi, Tha, Jha, Ña) still have no matching name.
- Choghadiya uses the standard day and night cycles and was derived from the common printed tables; compare with a trusted panchang before relying on it.
- Frontend type-checked with the local TypeScript compiler against stand-in declarations for the libraries (no real build, no browser test).

## v9: Document studio wording
- Standard wording in Hindi, Sanskrit, Marathi, Gujarati, Bengali, Tamil, Telugu, Kannada and Malayalam (27 short phrases each) was written without a native-speaker review. Every line is editable in the studio; please have a native speaker check it before printing in bulk.
- Indic fonts come from Google Fonts (Noto Serif family); if they fail to load offline, text falls back to the device font.

## v10: yearly Panchang and festivals
- Festival dates use simplified, documented rules (docs/FESTIVAL_RULES.md). Real panchangs apply extra regional and sectarian rules (for example Vaishnava Ekadashi, Bhadra avoidance, Dashami-viddha). Expect occasional one-day differences; such cases show an "also" date when the overlap is strong.
- The 2024 reference dates in backend/tests (Maha Shivaratri 8 Mar, Holika Dahan 24 Mar, Ugadi 9 Apr, Rama Navami 17 Apr, Janmashtami 26 Aug, Ganesh Chaturthi 7 Sep, Navratri 3 Oct, Vijayadashami 12 Oct, Makar Sankranti 15 Jan) come from published calendars I recalled and were NOT run against the real ephemeris here. Run pytest where pyswisseph is installed and compare with a trusted panchang.
- Eclipses, regional festivals outside the table, and non-Hindu festivals are not included. Years supported: 1583 to 2100.
- A full year takes a while (tens of seconds on a cold start); the function limit is set to 60 seconds in vercel.json.
