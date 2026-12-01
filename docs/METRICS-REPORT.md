# SocialLens Milestone 3 metrics

Sources are existing repository artifacts and deployment evidence supplied for
this milestone. No tests, audits or live deployments were run for this report.
Historical results must not be treated as measurements of the current commit.

## Testing and quality

| Metric | Recorded result | Source and limitation |
|---|---|---|
| Frontend baseline | 26 API tests, 0 failed; lint/build exit 0 | `frontend/tests/evidence/results.json`, November 2, 2026 |
| Frontend expanded suite | 42 tests, 0 failed; tests/coverage/lint/build exit 0 | Same artifact, branch `frontend-tests`, base commit `7a26308`; mocked API responses |
| Earlier Milestone 3 CI | 48 frontend tests reported passing | Project deployment handoff; no run log attached here; not a current-suite count |
| Milestone 3 deployment preparation | 57 frontend tests passed; 36 backend tests and 4 backend subtests passed; 92.68% combined backend statement/branch coverage | Earlier Codex deployment-preparation testing session, as previously reported; not a fresh run or a measurement of the current commit |
| Frontend coverage targets | 80% lines/statements/functions; 70% branches | `frontend/vitest.config.js`; all application JS/JSX included |
| Viewports | 375, 768, 1440px; no horizontal overflow recorded | `frontend/tests/evidence/results.json` and three screenshots; one macOS browser with synthetic data, not cross-platform proof |
| Defects recorded | 2 entries | `docs/quality/DEFECT-LOG.md`: image creation and missing image-post follow controls; not a complete defect-rate metric |
| PR #20 checks | All 5 required pre-merge checks and both post-merge workflows passed | Supplied production evidence; local Git confirms merge `e835c33` |
| Current backend test count/coverage | Unavailable | Earlier session results are recorded above; no current-commit report was located. Local `.coverage` alone does not establish a current result; CI runs pytest without coverage reporting. |
| Current vulnerability totals / complexity / duplication | Unavailable | CI configures dependency audits and linting; no current numeric report inspected. Historical npm audit recorded 6 moderate/2 high findings, not current vulnerability totals. |

### Coverage snapshots

| Source | Lines | Statements | Functions | Branches |
|---|---:|---:|---:|---:|
| Tracked November 2 evidence | 96.76% | 93.33% | 94.11% | 88.25% |
| Existing local generated report, run/commit unknown | 96.91% | 93.84% | 95.45% | 90.12% |

The first row comes from `frontend/tests/evidence/coverage-summary.json` and
matches `results.json`. The second is from the existing ignored
`frontend/coverage/coverage-summary.json` inspected locally; it is not committed
or rerun for this report. All four percentages are higher in that snapshot, but
its run date and commit are unknown, so it does not establish a dated coverage trend.
No newer CI coverage artifact with a known run was available for this review.

CI configuration (`.github/workflows/ci.yml` and the build workflow) provides
frontend coverage/build, backend tests, dependency audits, ESLint and focused
Ruff checks. Passing lint is a quality gate, not proof of zero defects.

## Deployment and production evidence

The following measurements are supplied production records, not freshly timed runs.

| Event | Duration / outcome |
|---|---|
| Initial frontend deployment | 21.7 seconds |
| Successful backend deployment | 44.1 seconds |
| Automatic frontend deployment after PR #20 (`e835c33`) | 13.9 seconds |
| Manual backend persistence redeployment | 46.8 seconds |
| Earlier backend attempts | Health-check timeouts; count and durations unavailable |
| Initial production verification | 10 passed checks, 0 failed, 2 not verified at that time |
| Subsequent manual backend redeployment | Existing text post, image post and Supabase image remained accessible |

At least **four successful service deployments on November 30, 2026** are
documented: two frontend and two backend. This is an observed deployment-frequency
lower bound for that day, not the complete deployment history. Total attempts,
failure rate and a longer-term average remain unavailable. The frontend CD trigger
was observed; automatic backend CD is configured, while the recorded persistence
redeployment was manual.

Persistence references: text post `76f82241-e22d-48d3-a749-e6130ba40a98`;
image post `bd92cac0-2f7f-4887-bfe5-fb20f07d2a10`. Redeployment persistence does
not demonstrate backup recovery. See [deployment](deployment/DEPLOYMENT.md) for
URLs, CI/CD responsibilities and operational limitations.
