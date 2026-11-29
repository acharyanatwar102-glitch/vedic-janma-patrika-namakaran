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
