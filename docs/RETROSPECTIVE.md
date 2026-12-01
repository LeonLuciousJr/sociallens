# Semester Retrospective — SocialLens (CS 415)

- **Project:** SocialLens (`backend/` Django 6.1 + PostgreSQL 16, `frontend/` React + Vite 7)
- **Authors:** James Adler, Leon Lucious Jr.
- **Date:** 2026-11-30

---

## 1. Project Evolution Summary

Over the semester, SocialLens progressed from an initial prototype to a containerized, CI-gated full-stack application:
- **Architecture & API Design:** Enforced a clean `routes` → `services` → `repositories` layering in Django, hardened authentication around JWT `request.user` identity, and consolidated redundant `like`/`unlike` and `follow`/`unfollow` routes.
- **Frontend Stability & Testing:** Built a React + Vite 7 client with Vitest coverage thresholds (80% lines/statements/functions, 70% branches) and viewport verification (`tests/viewport-server.mjs`).
- **DevOps & Quality Gates:** Containerized the backend and PostgreSQL 16 with Docker Compose (`5433:5432`), added GitHub Actions pipelines (`build-check.yml` and `ci.yml`), coverage checks, and configured image builds.

---

## 2. What Went Well (Keep)

1. **API Planning:**
   Documenting plans for SocialLens early, especially in `docs/design`, helped the team work in parallel to complete work quicker.
2. **Layered Backend Separation (`routes` → `services` → `repositories`):**
   Isolating all Django ORM queries inside `app/repositories/` made business rules easier to test and kept endpoint refactors (such as merging `DELETE` handlers onto `api/like` and `api/follow`) localized without rewriting database logic.
3. **Automated CI Gates Catching Real Issues Early:**
   Adding parallel GitHub Actions jobs for `pip-audit`, `npm audit`, `Ruff`, and `npm run lint` caught dependency vulnerabilities and linting issues before they were merged to `main`.
4. **Contract-First Documentation (`docs/design/api-contract.md` & `CLAUDE.md`):**
   Maintaining explicit architectural rules in `CLAUDE.md` and keeping `api-contract.md` synchronized with backend serializers prevented drift between Django responses and frontend state expectations.
5. **Structured AI-Assisted Workflows:**
   Requiring AI tools to investigate existing files and propose a plan before editing sped up coding and testing while keeping human review.

---

## 3. What Caused Friction (Stop / Improve)

1. **Overscoped Backlog:**
   Our initial backlog was created with too many features for us to adequately complete in the time frame we had.
2. **Local vs. CI Environment Differences:**
   Cached `uvx` tools, `/dev/stdin` redirection differences, and local PostgreSQL port conflicts occasionally caused checks to pass locally on Windows but fail on fresh Linux GitHub Actions runners.
3. **Late Security Hardening:**
   Setting up strict dependency audits later required cleaning up an accumulated amount of unused imports and dependency vulnerabilities.
4. **Test Data Assumptions During Refactors:**
   During the endpoint consolidation refactor, assuming response field shapes without checking caused an avoidable test rework.

---

## 4. Concrete Action Items for Future Projects

| # | Lesson Learned | Concrete Action for Next Project |
|---|---|---|
| 1 | **Understanding Project Scope** | Spend more time getting an understanding of the scope and constraints of the project so fewer backlog items will be left unfinished. |
| 2 | **Shift CI & Docker Left** | Initialize `Dockerfile`, `docker-compose.yml`, and a minimal GitHub Actions CI pipeline (`lint` + `test` + `audit`) before writing feature endpoints. |
| 3 | **Keep AI Prompts Scoped & Verifiable** | Always include explicit repository constraints (`CLAUDE.md`), forbid weakening CI/lint checks, and pair every AI prompt with exact verification commands. |

---

## 5. Key Takeaways

The biggest takeaway from CS 415 and this project is that planning and adding quality checks early ultimately save a lot of time by allowing for better team cohesion and avoiding accumulating issues which need fixing in the future.