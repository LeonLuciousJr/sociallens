# Milestone 3 deployment: free-tier configuration

Deployed architecture: Render Free Static Site + Free Docker Web Service + Free
PostgreSQL 16; Supabase Free Storage holds public images. Deployment evidence
below is supplied milestone verification, not a new live check during this
documentation update. No real credentials belong in Git or VITE_*.

## Budget and availability

Choose Free plans only; do not enable paid upgrades or paid disks. Confirm the
account's bandwidth/build spending controls before creation: free compute does
not guarantee zero overage charges on a billing-enabled account. Stop rather than
accept any paid resource. Monitor both providers' storage/egress quotas.
The current Free PostgreSQL instance is reported to expire on **December 30, 2026**
(after its 30-day free lifetime). Back up and migrate before expiration; any paid
upgrade requires separate approval. Confirm the deadline in the provider dashboard.
Free web services sleep after inactivity and may take longer than the frontend's
12-second timeout to wake. Open the backend `/api/posts` first, then retry the UI.
Do not disable throttling to make demonstrations easier.

## Supabase Storage (manual)

1. Create a Free project and a **public** bucket named `sociallens-media`. Public
   images match the public feed; do not put private documents in this bucket.
2. Set the bucket file-size limit to 5 MiB and allow only intended image MIME types
   (for example image/jpeg, image/png, image/webp, image/gif). Backend ImageField
   validation and the streamed 5 MiB application limit still apply.
3. Generate S3 access credentials under Storage/S3 settings. Copy the exact endpoint
   and region shown there. These credentials bypass RLS and must remain backend-only;
   they are not Supabase anon keys or frontend session tokens. No anonymous write
   policy is required: the authenticated Django backend performs uploads.
4. Supply the public object base URL separately from the S3 endpoint. The backend
   writes with path-style S3 v4 requests (no object ACL), but returns escaped public
   URLs such as `https://PROJECT.supabase.co/storage/v1/object/public/sociallens-media/posts/...`.
   The public bucket is required; setting unsigned S3 URLs alone does not provide
   the correct Supabase public delivery URL.

## Render backend and database (manual)

Create Free PostgreSQL 16 and a Git-connected Free Docker Web Service in the same
region. Use branch `main` only after the deployment PR is approved and merged.
Backend root directory: `backend`; Dockerfile: `Dockerfile`; Docker context: `.`.
Use the image's entrypoint/default command. The deployed service uses **TCP health
monitoring**, rather than an HTTP health-check path. TCP confirms that the port
accepts connections; it does not verify Django responses, PostgreSQL or Supabase.
Use `GET /api/posts` separately for application-level verification. Earlier backend
deployment attempts encountered health-check timeouts.
Set the following backend environment values in Render (placeholders below):

| Variable | Production value |
|---|---|
| `DJANGO_SECRET_KEY` | Newly generated strong random secret; keep stable across deploys |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_READ_DOTENV` | `false` |
| `DJANGO_ALLOWED_HOSTS` | `YOUR-API.onrender.com` (hostname only) |
| `DJANGO_CORS_ALLOWED_ORIGINS` | `https://YOUR-FRONTEND.onrender.com` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://YOUR-FRONTEND.onrender.com` |
| `DJANGO_TRUST_PROXY` | `true` only behind Render's trusted HTTPS proxy |
| `DJANGO_SECURE_SSL_REDIRECT` | `true` |
| `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Render database internal connection details |
| `DB_PORT` | `5432` |
| `DB_SSLMODE` | `require` |
| `PORT` | `10000` (or Render's supplied port) |
| `MAX_IMAGE_UPLOAD_BYTES` | `5242880` |
| `USE_S3_STORAGE` | `true` |
| `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` | Generated Supabase S3 credentials |
| `S3_BUCKET_NAME` | `sociallens-media` |
| `S3_ENDPOINT_URL` | Exact HTTPS S3 endpoint from Supabase, usually `https://PROJECT.storage.supabase.co/storage/v1/s3` |
| `S3_REGION_NAME` | Exact region from Supabase |
| `S3_PUBLIC_BASE_URL` | `https://PROJECT.supabase.co/storage/v1/object/public/sociallens-media` |

Do not use `config.settings_test` in production. Startup applies committed
migrations with `migrate --noinput`, collects static assets, then starts one
Gunicorn worker listening on `$PORT`. WhiteNoise serves Django static assets;
Supabase serves uploaded media. No persistent Render disk is needed. No new model
schema is intended; the upload-path function now uses the author's UUID for new
files, without moving existing images. Old image URLs can still contain emails.

Local Docker Compose defaults `DJANGO_DEBUG` to `true` so Django serves filesystem
uploads. If your existing root `.env` or shell sets `DJANGO_DEBUG=False` (as in the
older README example), change that local value to `true` or remove it; explicit
values override the Compose default. Recreate the backend with
`docker compose up --build` after changing its environment.

For manual development, copy `backend/.env.example` to `backend/.env` without
overwriting existing credentials. Existing files need `DJANGO_DEBUG=true` and
`USE_S3_STORAGE=false`; restart `manage.py runserver` after updating them. Use
`DB_PORT=5433` when connecting to the Compose database, or your standalone database's
port (normally `5432`). Leave `VITE_API_ORIGIN` blank for the unchanged local proxy.
Leave HTTPS redirect/proxy settings false locally.

These are local-only settings: Render runs the Dockerfile, not Compose, and must
retain `DJANGO_DEBUG=false`, `DJANGO_READ_DOTENV=false`, and `USE_S3_STORAGE=true`
as listed above. Django's default remains debug off. CI settings are unchanged.
Startup does not create application users or seed data.

## Render frontend and CD (manual)

Create a Free Static Site connected to the same GitHub repository and `main`:
- Root: `frontend`; build: `npm ci && npm run build`; publish directory: `dist`.
- Set `NODE_VERSION=22` (supported Node 22 release, 22.12 or newer), matching CI.
- Set `VITE_API_ORIGIN=https://YOUR-API.onrender.com` before building. It is a public
  origin without `/api`, credentials, or query strings. A change requires a rebuild.
- Existing navigation is in React state, so no SPA route rewrite is required.

Allow the exact frontend origin on the backend. Never enable wildcard CORS or
credentialed cookie requests; the API uses Bearer tokens. Verify OPTIONS requests.

GitHub Actions handles **CI**; Render's native GitHub integration handles **CD**.
Set **Auto-Deploy → After CI Checks Pass** on both services. Automatic backend CD
is configured through this native integration; no GitHub Actions deploy job is used.
Keep GitHub's peer approval and required checks unchanged. Render builds the backend from Git; the
existing GHCR SHA image remains a CI artifact, not the deployed image source.
No deploy-hook secret or GitHub workflow change is required. Render treats skipped
and neutral checks as passing, so required validations must actually execute.
Frontend/backend releases are independent; preserve backward-compatible interfaces.

## Recorded production deployment

- Frontend: https://sociallens-frontend-zv3z.onrender.com
- Backend: https://sociallens-backend-5u3y.onrender.com
- PR #20, merge commit `e835c33`, passed all five required pre-merge checks and
  both post-merge workflows. Render automatically deployed the frontend in
  **13.9 seconds**, demonstrating CI-gated CD after the footer update.
- Initial frontend deployment took **21.7 seconds**; successful backend deployment
  took **44.1 seconds**. Earlier backend attempts encountered health-check timeouts.
- A subsequent **manual** backend redeployment took **46.8 seconds**. The existing
  text post, image post and Supabase image remained accessible afterward. This
  verifies persistence across that redeployment, not a backup restoration.

These results were supplied for Milestone 3. See [metrics](../METRICS-REPORT.md)
for test sources and limitations and [risk register](../RISK-REGISTER.md) for
remaining risks. Keep test posts available for later persistence checks.

## Verification and release procedure

Before merging, run the existing CI checks unchanged:

```sh
cd frontend
npm test
npm run coverage
npm run lint
npm run build
# From backend/ with Python 3.13+, uv and a disposable PostgreSQL test database:
uv sync --frozen
uv run pytest
uv run python manage.py check
uv run python manage.py makemigrations --check --dry-run
uvx ruff check .
# From repository root (requires Docker):
docker build -t sociallens-deployment-check ./backend
```

Run `manage.py check --deploy` with production configuration and inspect warnings;
long-lived HSTS is intentionally not enabled before HTTPS is verified. Never run
pytest against the production database role/data. Do not generate migrations during
deployment. A failed migration stops startup; rollback code does not undo migrations.

After creation, verify and record the deployed SHA, CI URL, and both public URLs:
1. Public `/api/posts`, HTTPS, no redirect loop, CORS preflight, and static CSS return
   successfully. No debug traceback or secret is visible.
2. Signed-out Public feed works; personalized feeds and publishing require login.
3. Register/login/logout, text publication, image publication/rendering, like/unlike,
   follow/unfollow, Following and Liked membership all work against real data.
4. Images use HTTPS public Supabase URLs. Restart/redeploy the backend and confirm
   both posts and images persist. Test a too-large upload is rejected.
5. Observe failed-login logs and bounded throttling with a disposable test account:
   5 login requests/minute, 3 registration requests/hour. Do not stress-test. Verify
   proxy client identity cannot be bypassed by caller-supplied forwarding headers.
6. Record an approved merge deploying automatically after CI, and a failed check
   preventing deployment. Check small/medium/desktop viewports on the public site.

Existing API edge case: image-post requests that omit `body` raise a server error;
the frontend sends `body` (including an empty string), which is the verified flow.
One worker retains process-local throttle counters; restarts reset them. Do not
scale workers/instances without shared cache configuration. Existing image publishing
uploads twice and can leave unused objects; monitor free storage quotas. Email is
not a current feature; production selects SMTP but no mail delivery is configured.
Local tests do not use real Supabase operations, live credentials or remote deployments.

References: [Render free limits](https://render.com/docs/free),
[Render CI-gated deployment](https://render.com/docs/deploys),
[Supabase S3 authentication](https://supabase.com/docs/guides/storage/s3/authentication),
[Supabase S3 compatibility](https://supabase.com/docs/guides/storage/s3/compatibility),
[Supabase public delivery](https://supabase.com/docs/guides/storage/serving/downloads).
