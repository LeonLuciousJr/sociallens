# SocialLens — instructions for Claude

SocialLens is a social media sharing web application built for CS 415. Users register, log in, upload media, publish posts, and view several social feeds.

## Layout

- `backend/` — Django 6.1 + Django REST Framework API (Python 3.13, managed with `uv`, `djangorestframework-simplejwt`, PostgreSQL 16). Layers: `app/routes/` → `app/services/` → `app/repositories/`. Only `app/repositories/` may query Django ORM models directly.
- `frontend/` — React + Vite 7. Calls the API with relative `/api/...` and `/uploads/...` paths (Vite proxies them to `http://127.0.0.1:8000` in development).
- `docs/` — Project documentation, including `docs/BACKLOG.md` for sprint tracking, `docs/design/api-contract.md` for API specifications, and `docs/AI-WORKFLOW-LOG.md` for AI-assisted development records.

## Commands

- Database (Docker Compose): `docker compose up -d db` from the repository root (exposes PostgreSQL 16 on `localhost:5433`), or `docker compose up --build` for PostgreSQL + Gunicorn backend on `localhost:8000`.
- Backend tests & lint: `cd backend && uv run pytest` (uses `config.settings_test`; requires PostgreSQL running and configured in `backend/.env`). Lint/checks: `uv run python manage.py check` and `uvx ruff check .`.
- Frontend: `cd frontend && npm test`, `npm run coverage` (80% lines/statements/functions, 70% branches), `npm run lint`, `npm run build`.
- Visual viewport preview: `cd frontend && node tests/viewport-server.mjs` (synthetic data on `http://127.0.0.1:5174`).

## Rules

- Never trust identity from a request body or payload. Derive the authenticated user from `request.user` set by DRF JWT authentication (`IsAuthenticated`).
- Never return raw model instances or sensitive fields (such as password hashes) to the client. Serialize responses explicitly through DRF serializers.
- Every change comes with tests that would fail without it.
- Never weaken a check (CI job, Ruff/ESLint rule, coverage threshold, throttle rate, or test) to make it pass. Fix the underlying cause instead.
- Never write secrets into committed files. Root `.env` and `backend/.env` are excluded from Git and Docker images.
- Work on a branch and open a pull request (`main` is protected). Follow the Definition of Done and backlog tracking in `docs/BACKLOG.md` using Conventional Commits (`feat`, `fix`, `test`, `docs`, `refactor`, `chore`, `security`).