# alarm-service

Equipment alarm monitoring dashboard: FastAPI backend + React (Vite) frontend + PostgreSQL.

## Layout
- `backend/` — FastAPI app (`app/`), Alembic migrations (`migrations/`), pytest suite (`tests/`)
- `frontend/` — React + TypeScript (`src/`), Playwright tests (`e2e/`)
- `docs/api-spec.md` — the API contract. Backend responses and `frontend/src/api/types.ts` must both match it.

## Running
Backend (needs PostgreSQL; `DATABASE_URL` defaults to `postgresql+psycopg://alarm:alarm@localhost:5432/alarm`):
```
cd backend
pip install -e ".[dev]"
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```
Frontend (proxies `/api` to `API_PROXY_TARGET`, default `http://localhost:8000`):
```
cd frontend
npm ci
npm run dev
```

## Checks (same as CI)
Backend, from `backend/`:
```
ruff check . && ruff format --check .
mypy app tests
pytest                     # uses TEST_DATABASE_URL (default .../alarm_test); it drops and recreates tables
```
Frontend, from `frontend/`:
```
npm run lint
npm run typecheck
npm run build
npm run e2e                # API is mocked unless E2E_BASE_URL is set
```

## Conventions
- API errors always use `{"error": {"code": "...", "message": "..."}}`; codes are listed in `docs/api-spec.md`.
- Every schema change gets an Alembic migration.
- A change to an API field updates the backend schema, `docs/api-spec.md` and `frontend/src/api/types.ts` together.
- Screenshots for pull requests: `E2E_BASE_URL=http://localhost:5173 npm run screenshot` writes `e2e/screenshots/`.
- Commits and branches: see `CONTRIBUTING.md`.

## Language
- Everything written for people — issue comments, PR descriptions, reviews, chat replies, reports, postmortems — is in Traditional Chinese with Taiwan usage (繁體中文、台灣用語：資料庫、程式、伺服器、預設; not 数据库、程序、服务器、默认).
- Code, identifiers, commit messages and branch names stay in English.
