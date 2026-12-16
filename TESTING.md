# Test and verification guide

Run checks from each component directory. Use Python 3.12 to match CI and
Node.js 20.19+ to satisfy Vite 8 in the frontend/widget builds.

## Backend

```bash
cd backend
python -m pip install -r requirements.txt -r requirements-dev.txt
DATABASE_URL=sqlite+aiosqlite:///./test.db \
REDIS_URL=redis://localhost:6379/15 \
ENVIRONMENT=test SECRET_KEY=ci-test-secret-key-not-for-production \
python -m pytest tests --cov=app --cov-report=term-missing
ruff check app tests
python -m pip install pip-audit
pip-audit -r requirements.txt
```

## Frontend

```bash
cd frontend
npm ci --no-audit --no-fund
npm run typecheck
npm test
npm run build
```

Playwright E2E checks are separate from the unit test workflow:

```bash
npx playwright install --with-deps chromium
npm run e2e
```

Playwright starts a local Vite server automatically. Set
`PLAYWRIGHT_BASE_URL` when testing an externally managed deployment.

When using system Chrome instead of Playwright's downloaded browser, set
`PLAYWRIGHT_CHROMIUM_EXECUTABLE` to its path. If the environment lacks a
compatible Playwright FFmpeg binary, `PLAYWRIGHT_DISABLE_VIDEO=1` disables
video recording. The current browser suite covers public, accessibility, and
visual flows; its authenticated dashboard test requires E2E credentials and
is skipped when those credentials are absent. It does not replace a live
backend/WebSocket end-to-end workflow.

## Widget

```bash
cd widget
npm ci --no-audit --no-fund
npm run typecheck
npm test
npm run build
npm run build:budget
```

Widget unit tests use Node's built-in test runner and the installed TypeScript
compiler. They cover browser session persistence, visit tracking, Socket.IO
connection/event behavior, and required widget configuration. They do not yet
replace browser-level embedding or backend integration tests.

## Container and migration verification

On a Docker host, run `bash scripts/verify-docker.sh` from the repository root.
It builds and starts the production Compose stack under a unique project name,
waits for backend health (the startup command bootstraps a truly empty schema,
stamps its baseline, then applies Alembic upgrades),
prints the service logs, then removes only that isolated project's containers
and volumes. It does not target the default Compose project.

This script is not a substitute for testing an upgrade from a supported
existing database snapshot. Perform upgrade tests against a disposable copy,
never a production volume.

The current automated backend coverage is 50%. Existing Alembic revision files
do not define a supported historical-schema matrix; maintainers must identify
supported versions and run upgrade/data-preservation checks on disposable
database snapshots before releasing an upgrade.
