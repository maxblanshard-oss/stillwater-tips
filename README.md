# StillWater Tips

UK trout stillwater fishing tactics app. Personal use only.

## What it does

Fetches live weather conditions for UK trout reservoirs and recommends the top 3 tactics with evidence-backed reasoning — depth, line, fly, retrieve, and why it works.

**10 reservoirs:** Rutland Water, Grafham Water, Pitsford Water, Draycote Water, Eyebrook Reservoir, Farmoor Reservoir, Chew Valley Lake, Blagdon Lake, Bewl Water, Carsington Water.

## Stack

| Layer | Tech | Cost |
|-------|------|------|
| Frontend | React + Vite + Tailwind (PWA) | Vercel free |
| Backend | Python FastAPI | Render free + $0.25/mo disk |
| Database | SQLite | Included |
| Weather | Open-Meteo | Free, no key |
| AI (ingestion only) | Claude Haiku | ~£1-2 per full run |

## Development setup

### Backend

```bash
cd backend
python -m venv .venv
.venv/Scripts/pip install -e ".[dev]"   # Windows
# or: pip install -e ".[dev]"            # Mac/Linux

cp .env.example .env
# Edit .env — add ANTHROPIC_API_KEY if you want to run ingestion

python scripts/seed_db.py
uvicorn app.main:app --reload --port 8000
```

API docs at http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

App at http://localhost:5173 — the Vite proxy forwards `/api/*` to the backend.

### Install on iPhone

1. Deploy the frontend to Vercel (see below)
2. Open the Vercel URL in Safari on your iPhone
3. Tap Share → Add to Home Screen

## Deployment

### Backend → Render

1. Push to GitHub
2. Go to render.com → New → Blueprint → connect repo, point at `render.yaml`
3. Set env vars: `ANTHROPIC_API_KEY`, `BEARER_TOKEN`, `CORS_ORIGINS` (your Vercel URL)
4. Deploy

Free tier note: The service sleeps after 15 minutes of inactivity. Set up UptimeRobot (free) to ping `/health` every 5 minutes to prevent cold starts.

### Frontend → Vercel

1. Go to vercel.com → New Project → import GitHub repo
2. Set Root Directory: `frontend`
3. Add env var: `VITE_API_BASE_URL=https://your-render-app.onrender.com`
4. Deploy

## Building the knowledge library

The recommendation engine uses `TacticSignals` extracted from public web sources. After deployment, run ingestion locally:

```bash
cd backend
# Add URLs to ingestion/sources.py for each reservoir
# Then run:
.venv/Scripts/python -m ingestion.run_ingestion --reservoir "Rutland Water"
# Or all reservoirs:
.venv/Scripts/python -m ingestion.run_ingestion
```

This calls Claude Haiku (~£0.001 per source URL) and stores extracted tactics in the database.

## Architecture

```
iPhone Safari
     │
     ▼
React PWA (Vercel)
     │  /api/*
     ▼
FastAPI backend (Render)
     │
     ├── Open-Meteo (live weather, free)
     ├── SQLite (reservoirs + tactic signals)
     └── Recommendation engine (deterministic, no LLM)
```

Ingestion pipeline (runs locally, not in production):
```
Public URLs → fetch_text() → Claude Haiku → TacticSignals → SQLite
```
