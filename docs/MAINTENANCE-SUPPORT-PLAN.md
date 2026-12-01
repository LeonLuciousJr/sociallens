# SocialLens maintenance and support plan

These procedures describe planned maintenance. See the
[deployment guide](deployment/DEPLOYMENT.md) and [metrics report](METRICS-REPORT.md)
for existing automation and completed verification.

## Defects and change control

Use GitHub Issues for reproducible defects and support requests. Include expected
and actual behavior, affected release, reproduction steps and sanitized logs;
never include credentials or private user data. Record resolved defects in the
existing [defect log](quality/DEFECT-LOG.md).

Prioritize critical security exposure/data loss first, then unavailable core
flows, then degraded behavior, then cosmetic defects. Work on a separate branch,
add regression tests where appropriate, obtain peer review and require passing
CI before merging. Follow the existing [branching conventions](process/BRANCHING-COMMIT-CONVENTIONS.md).

## Maintenance schedule

| When | Activity |
|---|---|
| Per PR | Run frontend tests/coverage/lint/build and backend pytest/checks; review dependency audits, security effects and migration compatibility. Update relevant setup/API documentation when behavior changes. Preserve coverage thresholds and security controls. |
| Per deployment | Confirm CI and deployed commit; inspect Render logs, API HTTP responses, CORS and frontend loading. Check authentication, posts and image rendering with disposable content. Record deployment duration/outcome and persistence evidence. TCP health only checks that the service accepts a connection. |
| Weekly | Review open Issues, dependency advisories, failed deployments and backend logs. Check PostgreSQL expiration/capacity and Supabase storage/egress usage; review backup status and documentation drift. |
| As needed | Reproduce defects safely, patch dependencies on reviewed branches, rotate exposed credentials, investigate failed logins/throttling, and restore service using the recovery procedure below. |

## Data, storage and security

Export PostgreSQL before **December 30, 2026** and migrate to an available service
before expiration. A paid upgrade requires separate budget approval. Plan regular
backups, protect exports outside Git and test restoration into an isolated database.
No completed backup or restore drill is recorded.

Supabase images are public by design; never upload sensitive documents. Retain
image validation and upload-size limits, confirm bucket restrictions and monitor
duplicate/orphaned objects. Do not delete objects without checking post references.
Back up media separately from PostgreSQL; database backups contain references,
not image bytes. Review environment secrets, HTTPS/CORS settings and authentication
controls without weakening them for demonstrations.

## Recovery

1. Identify the failing release and review sanitized Render/CI logs. Distinguish
   cold starts from persistent application failures; retry after warm-up.
2. If rollback is available in the Render dashboard, redeploy a known-good release
   after checking database compatibility. Otherwise prepare a reviewed revert PR
   and let CI-gated CD deploy it. No completed rollback is recorded.
3. Startup applies committed migrations. Code rollback does not reverse database
   migrations; use a reviewed recovery plan and an available backup for data damage.
   Avoid destructive reverse migrations and never test restoration over live data.
4. Verify API, login, public/personalized feeds, posts and existing Supabase images;
   document the incident and follow-up work in the Issue and defect log.

Keep local and production instructions distinct. See the deployment guide for
commands, variables and known limitations rather than duplicating configuration.
