# Deployment: GitHub + Neon + Vercel only (no other host)

One Vercel project serves BOTH the website (frontend/dist) and the API (api/index.py -> backend/app).
Because they share one address, no CORS setting and no VITE_API_URL are needed.

## 1. GitHub
Unzip the project. On github.com create a repository, then "Add file > Upload files" and drag the UNZIPPED folders and files
(api, backend, frontend, database, docs, scripts, vercel.json, requirements.txt, .vercelignore, .gitignore, README.md).
Never upload the .zip itself or node_modules. Keep `frontend/package-lock.json` if you have one.

## 2. Neon (database)
neon.tech > Create project > Connect > copy the connection string (postgresql://..., must contain sslmode=require).
Seed it once from your computer (needs Python): in the project folder run
  pip install "psycopg[binary]"
  Windows PowerShell:  $env:DATABASE_URL="PASTE"; python scripts/seed.py
  Mac/Linux:           DATABASE_URL="PASTE" python scripts/seed.py
Expect "nakshatra_padas 108". (The app also works without a database; only "save a link" needs it.)

## 3. Vercel
vercel.com > Sign up with GitHub > Add New > Project > Import your repository.
- Root Directory: leave as the repository root (do NOT choose frontend).
- Framework Preset: Other. Build settings come from vercel.json.
- Environment Variables: `DATABASE_URL` (Neon string, optional), `NOMINATIM_USER_AGENT` (e.g. `vedic-janma-patrika/1.0 (you@example.com)`).
- Deploy. Your site: https://<project>.vercel.app

## 4. Test
- https://<project>.vercel.app/api/health  -> {"status":"ok", "astro_engine":"ok ..."}
- https://<project>.vercel.app/api/config  -> JSON with settings (confirms the API is reachable)
- Open the site > Create > pick a city > Generate.

## Local development
Backend: `cd backend && pip install -r requirements.txt pytest uvicorn && pytest && uvicorn app.main:app --reload`
Frontend: `cd frontend && npm install && npm run dev` (Vite forwards /api to port 8000).

## Free domain / name
Project Settings > Domains lets you rename the free *.vercel.app address (the project name). Custom domains cost money.

## Common errors
- Build fails at "pyswisseph": open the build log and send it; the wheel for Vercel's Python version may be missing.
- "Serverless Function exceeds 250 MB": remove `timezonefinder` from requirements.txt (the app then falls back to India = Asia/Kolkata and otherwise needs a manually typed timezone).
- API returns 404 on /api/...: confirm vercel.json is at the repository ROOT and Root Directory is not `frontend`.
- 504/timeouts on the first call: a cold start; retry.
- Place search says unavailable: Nominatim rate limit; set NOMINATIM_USER_AGENT, or pick from the built-in city list.
- Never put DATABASE_URL in any variable starting with VITE_ (those are public).
