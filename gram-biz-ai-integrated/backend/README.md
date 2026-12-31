# Gram-Biz AI Backend (FastAPI)

FastAPI service powering business feasibility scoring, loan structuring,
market & risk analysis, SWOT generation, 12-month startup guidance, and
contextual advisory chat, with SQLite persistence.

## Setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # optional
uvicorn app.main:app --reload --port 8000
```

Interactive OpenAPI docs: `http://localhost:8000/docs`

## Configuration (`backend/.env`)

| Variable | Default | Description |
| --- | --- | --- |
| `APP_NAME` | `Gram-Biz AI API` | API title shown in docs and `/health` |
| `APP_VERSION` | `1.1.0` | API version string |
| `ENV` | `development` | Environment label |
| `LOG_LEVEL` | `INFO` | Python logging level |
| `CORS_ORIGINS` | local Vite/dev ports | Comma-separated allowed origins |
| `GRAMBIZ_DB_PATH` | `backend/grambiz.db` | SQLite database file path |
| `GRAMBIZ_DATA_DIR` | `backend/app/data` | Directory holding JSON reference datasets |

## Key Endpoints

- `GET /` — Service banner
- `GET /health` — Health check with database and dataset counts
- `GET /metadata/locations` — Reference locations from `locations.json`
- `GET /metadata/businesses` — Business category metadata from `businesses.json`
- `GET /metadata/schemes` — Loan scheme definitions from `schemes.json`
- `POST /assessment/` — Full assessment (financial, market, risk, SWOT, feasibility), saved to SQLite
- `GET /assessment/` — List recent saved assessments
- `GET /assessment/{id}` — Retrieve a saved assessment
- `DELETE /assessment/{id}` — Delete a saved assessment
- `POST /financial/` — Standalone project cost, scheme, and EMI calculator
- `POST /business/` — Standalone SWOT business report
- `POST /monthly-plan/` — 12-month startup guidance plan, saved to SQLite
- `POST /chatbot/` — Contextual advisory chatbot

## Running Tests

```bash
cd backend
python -m unittest discover -s tests -v
```
