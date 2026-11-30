# AI-Assisted Workflow Log: API Endpoint Merging & Toggle Buttons

- **Feature / Refactor:** Consolidate `like`/`unlike` and `follow`/`unfollow` API endpoints into RESTful `POST`/`DELETE` routes and merge their UI buttons into fixed-size idempotent toggles.
- **AI Tool Used:** Claude Code
- **Repository:** SocialLens (`backend/` Django 6.1 + DRF + `uv`, `frontend/` React + Vite 7)

---

## 1. Summary of Scope

Used AI assistance to plan, implement, and verify:
1. **Backend API Consolidation (`backend/`):** Replaced `api/unlike` and `api/unfollow` with `DELETE` handlers on `api/like` and `api/follow` across routes, services, and repositories while keeping requests idempotent.
2. **Frontend Button Consolidation (`frontend/`):** Merged separate Like/Unlike and Follow/Unfollow actions into single state-aware toggle buttons with stable layout sizing so label changes do not shift surrounding elements.
3. **Contract & Test Updates (`docs/design/api-contract.md`, `backend/tests/`, `frontend/tests/`):** Updated API documentation and adapted/added backend `pytest` and frontend Vitest tests for the consolidated routes and UI toggles.

---

## 2. Prompt & Decision Log

### Initial Planning Prompt Used

~~~~markdown
I want to refactor SocialLens's social endpoints. Please investigate and give me a plan before changing any files.

Goals:
1. The API will consolidate `api/like` and `api/unlike` into the one endpoint: `api/like`.
   `api/unlike` should be replaced with a DELETE route to `api/like`.
2. The API will consolidate `api/follow` and `api/unfollow` into the one endpoint: `api/follow`.
   `api/unfollow` should be replaced with a DELETE route to `api/follow`.
3. The client-side buttons for like & unlike and follow & unfollow should also be merged.
   The code should check whether either condition is true and make the button toggle to the other condition.
   The button should be formatted such that its position and sizing on the page does not change when displaying either label.
   Each button press should remain idempotent.
4. Update the documentation in `docs/design/api-contract.md` to reflect the new API usage.

Constraints: follow CLAUDE.md; no new dependencies; keep the existing tests passing,
updating them only where the new behavior requires it. Do not commit the changes so I can verify them first.

Done means:
- Backend: `cd backend && uv run python manage.py check`, `uvx ruff check .`, and `uv run pytest` all pass, with new unit/integration tests covering `POST` and `DELETE` on `api/like` and `api/follow` (including idempotent repeat calls).
- Frontend: `cd frontend && npm run lint` and `npm run build` all pass, with component/integration tests verifying toggle behavior, idempotency, and stable button sizing.
- Docs: `docs/design/api-contract.md` reflects the consolidated endpoints and HTTP methods.
~~~~

### Accepted, Edited, and Rejected Decisions

| # | Area | What Was Proposed by AI | Decision | Rationale |
|---|------|-------------------------|----------|-----------|
| 1 | Implementation Plan | Investigated existing routes, services, repositories, and frontend components before editing files. | **Accepted** | Confirmed clean separation across `app/routes/`, `app/services/`, and `app/repositories/` per `CLAUDE.md` before modifying code. |
| 2 | Backend Routes (`api/like`, `api/follow`) | Single DRF `APIView` per resource with `post()` and `delete()` methods. `POST` returns 201 when created and 200 when it already exists; `DELETE` returns 204. Legacy `unlike` and `unfollow` routes removed. | **Accepted** | Kept the status codes and response bodies the existing views used, and kept the paths without trailing slashes. Idempotent repeats are covered by integration tests. |
| 3 | Frontend Toggle Buttons | One toggle per relationship, with its label set from the viewer's `likedByMe` / `followingAuthor` flag. Each label is rendered in a hidden sizer in the same grid cell, so the button keeps the widest label's size. Buttons are disabled while a request is pending. | **Accepted** | Kept the stacked-label layout, which needs no magic-number `min-width`. Kept the pending guard, so repeated presses send one request. Dropped the old filter-based hiding because a state-aware toggle always shows the correct label. |
| 4 | Tests & API Docs | Replaced the legacy `/unlike` and `/unfollow` tests with `POST`/`DELETE` idempotency tests. Rewrote `docs/design/api-contract.md` for the consolidated endpoints. | **Accepted with edits** | Tests were added for repeated calls, legacy-route 404s, auth on both methods, and the viewer flags across users and anonymous requests. Corrected a wrong assumption in an old test: `likes` is a list of ids, so the test checks its length. Also corrected the feed response shape in the contract doc. Some extra fluff in `api-contract.md` was cut. |

---

## 3. Verification Performed

- **Backend checks & tests:** Ran `uv run python manage.py check`, `uvx ruff check .`, and `uv run pytest`; confirmed all existing and new `POST`/`DELETE`/idempotency tests pass.
- **Frontend checks & coverage:** Ran `npm run lint`, `npm run coverage`, and `npm run build`; confirmed toggle state transitions, fixed button dimensions, and coverage thresholds pass.
- **Manual review:** Inspected `git diff` across `backend/`, `frontend/`, and `docs/design/api-contract.md` before committing.