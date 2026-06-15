# Telescope Construction GTM Engine

A local MVP for a VC-style company brain and sourcing engine.

This was built from the interview context: Telescope Partners is building internal tooling to structure meeting notes, market signals, and company data so investors can do faster market analysis and make the firm’s knowledge promptable. This project turns that idea into a working construction-tech sourcing cockpit for finding USA startups before they visibly raise.

## What It Does

- Ingests startup records from deterministic seed data, with an optional Harmonic-style adapter boundary.
- Normalizes companies, founders, evidence, signals, features, scores, activation items, and partner feedback into SQLite.
- Uses Dagster assets for the three-engine workflow:
  - Data foundation
  - Data modeling
  - Data activation
- Scores construction-tech startups by fit, momentum, timing, relationship strength, and data confidence.
- Shows a React dashboard with ranked companies, score breakdowns, evidence, founder briefs, outreach drafts, and feedback actions.

## Tech Stack

- Python, FastAPI, Dagster, SQLite
- React, Vite, TypeScript
- Seed fixtures for demo data
- Optional Harmonic API environment variables

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .[dev]
npm install
.\.venv\Scripts\python.exe -m telescope_gtm.cli materialize
.\.venv\Scripts\python.exe -m uvicorn telescope_gtm.api:app --host 127.0.0.1 --port 8000
npm run dev
```

Open:

- Dashboard: `http://127.0.0.1:5173`
- API docs: `http://127.0.0.1:8000/docs`

## Environment

Copy `.env.example` to `.env` if needed.

```text
DATABASE_URL=sqlite:///data/telescope.db
HARMONIC_API_KEY=
HARMONIC_API_BASE_URL=
PUBLIC_FETCH_ENABLED=false
```

The app works without API keys by using demo seed data.

## Useful Commands

```powershell
.\.venv\Scripts\python.exe -m telescope_gtm.cli materialize
.\.venv\Scripts\python.exe -m pytest
npm run build
```

## Project Shape

```text
backend/telescope_gtm/      Python backend, scoring, pipeline, API
backend/telescope_gtm/fixtures/seed_companies.json
src/                        React dashboard
tests/                      Backend and API tests
scripts/                    Local dev launch helpers
```

## Notes

Seed companies are synthetic demo records. The Harmonic adapter is intentionally conservative because Harmonic API access is typically account-gated; add real account-specific mapping inside `backend/telescope_gtm/sources/harmonic.py`.
