# Gram-Biz AI — Integrated Full Stack

This package has the **backend** (FastAPI, port 8000) and **frontend**
(React + Vite, port 5173) wired together and tested end-to-end.

## What was integrated

- `frontend/src/services/api.js` — talks to all 5 backend endpoints
  (`/assessment/`, `/financial/`, `/business/`, `/chatbot/`, `/monthly-plan/`)
- `frontend/.env` — `VITE_API_URL=http://localhost:8000`
- `backend/app/main.py` — CORS opened up so the Vite dev server can call it
- `Assessment.jsx` — submits to `POST /assessment/` and stores the real
  AI result (financial structuring, SWOT, market, risk, feasibility)
- `Dashboard.jsx` — scores, recommendation, financial structuring and
  SWOT sections all read from the real backend response
- `LoanSchemes.jsx` — eligibility pre-screening uses the real feasibility
  score/decision/warnings and shows your matched scheme + EMI
- `MonthlyTracker.jsx` — now reachable from the Dashboard, calls
  `POST /monthly-plan/` and shows the real 12-month AI guidance plan
- `Chatbot.jsx` — built from scratch, floating widget wired to
  `POST /chatbot/`, mounted on Dashboard / Loan Schemes / Monthly Tracker

## How to run

You'll need two terminals open in VS Code (`` Ctrl+` `` then the `+` icon
for a second one).

### Terminal 1 — Backend (FastAPI)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload --port 8000
```

Backend will be live at `http://localhost:8000`. You can check
`http://localhost:8000/docs` for interactive Swagger docs.

### Terminal 2 — Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Frontend will be live at `http://localhost:5173`.

Open that URL, go through **Assessment**, and you should see real
AI-generated numbers on the Dashboard, Loan Schemes and Monthly Tracker
pages, plus a working chatbot (bottom-right bubble).

## Notes / known limitations

- The mapping dataset (`backend/app/data/locations.json`) currently only
  has 3 sample villages (Sulur, Pollachi, Annur — all in Coimbatore).
  Any other location will still work, but market data falls back to
  sensible defaults (`market.data_source` will say `"default_assumption"`
  instead of `"mapping_dataset"`) until more rows are added.
- `Roadmap.jsx`, `BusinessPlan.jsx`, `BusinessGuide.jsx`, `MarketingPlan.jsx`
  and the "Reports" forecast still use their original local/heuristic
  logic — there's no matching backend endpoint for those yet. They were
  left untouched and still work off the same `gramBizAssessment` data.
- `StartupCalculator.jsx` (item-by-item cost breakdown) is also still
  local-only; it's a different kind of estimate than the backend's
  project-cost calculation shown on the Dashboard/Loan Schemes pages.
