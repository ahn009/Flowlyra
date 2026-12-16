# FlowLyra

FlowLyra is a multi-tenant customer support platform: real-time visitor-to-agent
chat, ticketing, a knowledge base, AI-assisted agent workflows, customer
engagement, and developer integrations (API keys, webhooks, SDKs), in a single
repository.

> **Project status:** FlowLyra is under active development and has not had a
> tagged release yet. The core chat, inbox, ticketing, and knowledge-base
> flows are implemented; several channel, integration, billing, and
> enterprise surfaces are partial or experimental and need configuration with
> real third-party credentials before they do anything useful. See
> [ROADMAP.md](ROADMAP.md) for an honest breakdown of what is stable, partial,
> and planned, and [CHANGELOG.md](CHANGELOG.md) for release history.
>
> **License:** [MIT](LICENSE).

## The problem it solves

Small support teams typically stitch together a live-chat widget, a helpdesk,
a knowledge base, and a pile of integrations, each with its own login and data
silo. FlowLyra puts those pieces in one self-hostable stack: a visitor chats
from an embeddable widget, agents answer from a shared inbox, conversations
convert to tickets, answers come from a knowledge base (with optional AI
assistance for the agent, not as a replacement for the human conversation),
and everything is scoped per organization so one deployment can serve many
teams/tenants.

## Who it is for

- **Support teams** that want live chat + ticketing + knowledge base in one
  workspace.
- **SaaS products** that want to embed support chat into their own site via
  the widget and drive it through the platform API / SDKs.
- **Developers / self-hosters** evaluating or extending a FastAPI + React
  support platform rather than paying per seat for a hosted helpdesk.

## Features

Implemented in this repository (backend routers in `backend/app/api/`,
frontend routes in `frontend/src/App.tsx`):

- **Real-time chat** — visitor-to-agent chat over Socket.IO, embeddable
  TypeScript widget (`widget/`), public chat page, pre-chat/offline/CSAT
  forms in the widget.
- **Agent workspace** — inbox, archives, chat assignment/transfer/resolution,
  notes, tags, convert-to-ticket, contacts, supervision view.
- **Ticketing** — ticket lifecycle, comments, and workflow endpoints.
- **Knowledge base** — admin KB management, public KB pages
  (`/kb/:orgSlug`, `/kb/:orgSlug/:slug`), chatbot configuration, AI knowledge
  sources.
- **AI assistance (optional, bring your own key)** — reply suggestions,
  summarization, sentiment, and RAG knowledge search with an OpenAI or
  Anthropic provider abstraction. Disabled/unconfigured without API keys.
- **Multi-tenancy & auth** — organization-scoped data access, JWT access +
  refresh tokens, invites, password reset, optional cookie auth, RBAC,
  audit logs.
- **Engagement** — proactive triggers, campaigns, goals, and traffic views
  (`/engage/*`).
- **Analytics** — reporting, exports, CSAT/response-time/agent stats,
  scheduled reports.
- **Developer platform** — scoped API keys, outbound webhooks, a public
  platform API under `/api/v1/platform/*`, Node/Python/PHP SDKs in `sdk/`,
  and a developer portal page.
- **Security controls** — rate limiting, CSRF protection, dynamic CORS,
  security headers, 2FA, CAPTCHA options, IP allowlists, visitor bans,
  retention settings, SAML/SCIM and OAuth code paths.
- **Uploads** — validated file upload with optional S3 storage.

Partial / experimental — code exists but expect gaps, and most need real
third-party credentials to exercise at all:

- Channel adapters (email, WhatsApp, Messenger, Telegram, SMS/Twilio) and
  integrations (Slack, HubSpot, Salesforce, Shopify, Zapier, Stripe,
  Google Analytics).
- Stripe billing/subscriptions (needs Stripe keys and price IDs).
- Push notifications (web VAPID / FCM / APNS configuration).
- Voice/video settings (WebRTC STUN/TURN configuration only).
- E-commerce/product foundations, "gaps" and "polish" parity endpoints.
- Electron desktop shell (`desktop/`) — a thin wrapper that opens the web
  workspace; not a packaged/distributed app.

## Tech stack

| Area | Stack |
| --- | --- |
| Backend | Python 3.12 (Docker/CI), FastAPI 0.168, SQLAlchemy 2 (async), Alembic, Pydantic v2, python-socketio, Celery 5, Redis, PostgreSQL 15 |
| Frontend | React 18, Vite 8, TypeScript 5.5 (strict), React Router 7, TanStack Query, Zustand, Tailwind CSS 3, Vitest, Playwright |
| Widget | Vanilla TypeScript, Vite 8 library build (IIFE `widget.js`), Socket.IO client |
| Desktop | Electron 45 shell |
| SDKs | Node.js, Python, PHP clients for `/api/v1/platform/*` |
| Infra | Docker Compose (dev + prod), nginx, optional Sentry |

## Architecture

```mermaid
flowchart LR
    Visitor["Visitor on customer site"] --> Widget["Embeddable widget (widget/)"]
    Agent["Agent / admin browser"] --> Frontend["React workspace + public site (frontend/)"]
    Widget -->|"HTTP /api/v1/widget/init"| API
    Widget -->|"Socket.IO /socket.io"| API
    Frontend -->|"REST /api/v1/* + Socket.IO"| API["FastAPI + Socket.IO ASGI app (backend/app/main.py)"]
    API --> PG[("PostgreSQL — tenant data")]
    API --> Redis[("Redis — sockets, rate limits, token revocation, cache")]
    API --> Celery["Celery workers (backend/app/workers/)"]
    Celery --> Redis
    Celery --> PG
    API -.->|"optional, bring your own keys"| Ext["AI providers · S3 · SendGrid · Stripe · channel/integration APIs"]
    SDK["Node / Python / PHP SDKs (sdk/)"] -->|"X-API-Key, /api/v1/platform/*"| API
```

## Repository layout

```text
backend/    FastAPI API, Socket.IO app, SQLAlchemy models, Alembic migrations,
            Celery workers, channel/integration adapters, pytest suite
frontend/   React + Vite + TypeScript workspace, public site, developer
            portal, admin/settings screens, Vitest + Playwright tests
widget/     Embeddable TypeScript chat widget (Vite library build)
desktop/    Electron shell that opens the web workspace
sdk/        Node.js, Python, and PHP API clients
docker/     Development and production Docker Compose files, nginx config
docs/       Security hardening + legal template notes; docs/planning/ holds
            internal planning documents (not compliance attestations)
qa/load/    k6 load tests (widget init concurrency, Socket.IO capacity)
```

## Prerequisites

- Docker Engine with the Docker Compose plugin (recommended path), **or**
- Python 3.11+ and Node.js 20.19+ for running services directly, plus your own
  PostgreSQL 15 and Redis 7.
- k6 only if you want to run the `qa/load/` tests.

## Quick start with Docker (development)

```bash
cp .env.example .env
cd docker
docker compose up --build
```

This starts `postgres` (host port **5433**), `redis`, `backend`, `celery`,
`frontend`, and `widget`. The backend container runs Alembic migrations and
seeds development data on startup — **never reuse that startup command or the
seeded accounts outside local development.**

| Service | URL |
| --- | --- |
| Frontend (workspace + public site) | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API docs (Swagger UI) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| Widget dev/test page | http://localhost:5174 |
| PostgreSQL (from host) | `localhost:5433` |

Seeded local-only login (created by `backend/scripts/seed_dev.py` in the
`test-org` organization):

- Email: `admin@flowlyra.dev`
- Password: `Dev@12345`

Stop with `docker compose down` (add `-v` to also delete the database volume).

## Configuration

Backend settings are defined in `backend/app/config.py` (Pydantic settings,
environment variables are the upper-case field names) and read from the
environment / a `.env` file. `.env.example` covers the common subset; the
table below lists the important variables. Use placeholder values only in
committed files — never commit real secrets.

| Variable | Required | Purpose / default |
| --- | --- | --- |
| `DATABASE_URL` | Yes | Async SQLAlchemy URL, e.g. `postgresql+asyncpg://user:pass@host:5432/dbname` |
| `REDIS_URL` | Yes | Redis for sockets/cache/rate limits, e.g. `redis://localhost:6379/0` |
| `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` | Yes (workers) | Redis DBs 1 and 2 by default |
| `SECRET_KEY` | Yes | Token signing key; **must** be a strong random value (32+ chars) when `ENVIRONMENT` is `production`/`staging` — the app refuses to start otherwise |
| `ENVIRONMENT` | Yes | `development` (default), `staging`, or `production` |
| `CORS_ORIGINS` | Yes in prod | Comma-separated trusted origins (default: local frontend/widget) |
| `API_BASE_URL` / `FRONTEND_BASE_URL` | Yes in prod | Public base URLs used in links/callbacks |
| `ACCESS_TOKEN_EXPIRE_MIN` / `REFRESH_TOKEN_EXPIRE_DAYS` | No | Token lifetimes (60 min / 30 days) |
| `USE_COOKIE_AUTH` | No | Enable cookie-based auth (`false` by default) |
| `AI_PROVIDER` | No | `openai` (default) or `anthropic` |
| `OPENAI_API_KEY` / `OPENAI_MODEL` | For AI features | OpenAI credentials/model |
| `ANTHROPIC_API_KEY` / `ANTHROPIC_MODEL` | For AI features | Anthropic credentials/model |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` / `AWS_S3_BUCKET` / `AWS_REGION` | For S3 uploads | Object storage |
| `SENDGRID_API_KEY` / `FROM_EMAIL` | For email | Transactional email |
| `STRIPE_SECRET_KEY` / `STRIPE_PUBLISHABLE_KEY` / `STRIPE_WEBHOOK_SECRET` / `STRIPE_*_PRICE_ID` | For billing | Stripe billing; price IDs per plan, monthly and annual |
| `OAUTH_GOOGLE_*` / `OAUTH_MICROSOFT_*` | For social login | OAuth client credentials |
| `SAML_SP_ENTITY_ID` / `SAML_SP_ACS_BASE_URL` | For SAML SSO | SAML service-provider settings |
| `HCAPTCHA_*` / `RECAPTCHA_*` | For CAPTCHA | Widget/auth CAPTCHA keys |
| `ENCRYPTION_KEY` / `KMS_PROVIDER` / `KMS_KEY_ID` | No | Column encryption key (derived from `SECRET_KEY` if unset) / KMS wrapping |
| `OAUTH_SHOPIFY_*` / `OAUTH_SLACK_*` / `OAUTH_SALESFORCE_*` / `OAUTH_HUBSPOT_*` / `OAUTH_GITHUB_*` | Per integration | Integration OAuth credentials |
| `PUSH_VAPID_*` / `FCM_SERVER_KEY` / `APNS_*` | For push | Web/mobile push notifications |
| `WEBRTC_STUN_URLS` / `WEBRTC_TURN_*` | For voice/video | Production/staging TURN requires `WEBRTC_TURN_SHARED_SECRET` (coturn REST mode); static TURN credentials are accepted only outside production/staging |
| `SENTRY_DSN` / `SENTRY_ENVIRONMENT` / `SENTRY_TRACES_SAMPLE_RATE` | No | Error tracking |
| `LOG_LEVEL` / `JSON_LOGS` | No | Logging |

Frontend variables live in `frontend/.env.example`:

| Variable | Purpose |
| --- | --- |
| `VITE_API_BASE_URL` | API base, e.g. `http://localhost:8000/api/v1` |
| `VITE_SOCKET_URL` | Socket.IO origin, e.g. `http://localhost:8000` |

Inbound email ticket delivery requires each organization to configure a
minimum 32-character `inbound_email_secret` through `PATCH /api/v1/admin/org`
and send it in the `X-FlowLyra-Inbound-Secret` request header. The value is
encrypted at rest and masked in organization responses. Existing organizations
without a configured secret receive a service-unavailable response until it
is set; this endpoint currently has no dashboard form, so configure it through
the authenticated admin API before enabling provider delivery.

## Local development without Docker

You need PostgreSQL and Redis running (the Docker Compose `postgres`/`redis`
services work fine for this; note Postgres is on host port 5433).

### Backend

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
# Point DATABASE_URL / REDIS_URL / CELERY_* at your services, e.g. via ../.env
# or exported variables. If using the Compose Postgres from the host,
# DATABASE_URL must use port 5433.
python -m scripts.bootstrap_database   # for a truly empty database only
alembic upgrade head
python -m scripts.seed_dev   # local dev data only
uvicorn app.main:app --reload --port 8000
```

Celery worker (separate terminal, same venv):

```bash
cd backend
celery -A app.workers.celery_app worker --loglevel=info
```

### Frontend

```bash
cd frontend
cp .env.example .env   # adjust if your API is not on localhost:8000
npm install
npm run dev            # http://localhost:5173
```

### Widget

```bash
cd widget
npm install
npm run dev -- --port 5174   # dev/test page; plain `npm run dev` uses 5173
npm run build                # produces dist/widget.js (IIFE bundle)
```

### Desktop shell

```bash
cd desktop
npm ci
npm start   # opens http://localhost:5173/inbox; override with FLOWLYRA_DESKTOP_URL
```

## Database migrations

Alembic migrations live in `backend/migrations/versions/` and read
`DATABASE_URL` from settings (`backend/migrations/env.py`).
For an empty database, run the safe current-schema bootstrap first; it refuses
to alter databases that contain tables but lack Alembic tracking. Existing
versioned databases continue through ordinary Alembic upgrades.

```bash
cd backend
python -m scripts.bootstrap_database   # empty database only; safe no-op if versioned
alembic upgrade head
alembic revision --autogenerate -m "describe change"
alembic downgrade -1
```

## Usage examples

### Embed the widget

Serve the built `widget.js` from your own hosting and point it at your API:

```html
<script>
  window.FlowLyraConfig = {
    orgSlug: "your-org-slug",
    apiUrl: "https://api.example.com"
  };
</script>
<script async src="https://example.com/widget.js"></script>
```

For local development, `widget/index.html` is a test page preconfigured with
`orgSlug: "test-org"` against `http://localhost:8000`.

### Call the platform API

SDKs in `sdk/` (Node, Python, PHP) authenticate with an `X-API-Key` header
against `/api/v1/platform/*`. They are source-only in this repo — they are
not published to npm/PyPI/Packagist, so use them from the repository or
vendor them. See [sdk/README.md](sdk/README.md).

### API documentation

The FastAPI app serves interactive docs at `/docs` (Swagger UI), `/redoc`,
and the OpenAPI schema at `/openapi.json` on the backend origin. The API
itself is mounted under `/api/v1` (auth, widget, chats, tickets, contacts,
agents, admin, analytics, engage, integrations, upload, audit, billing,
notifications, api-keys, webhooks, platform, kb, ai, chatbot, channels,
security, scim, ecommerce, gaps, polish, public).

## Testing

See [TESTING.md](TESTING.md) for complete backend, frontend, widget, E2E, and
isolated Docker verification commands. Current Docker startup, migration,
remote CI, and dependency audit status is tracked in
[OPEN_SOURCE_READINESS_REPORT.md](OPEN_SOURCE_READINESS_REPORT.md).

```bash
# Backend (needs PostgreSQL + Redis, or the CI service setup in
# .github/workflows/deploy.yml)
cd backend && pytest -q

# Frontend unit tests, types, build
cd frontend && npm test && npm run typecheck && npm run build

# Frontend Playwright suites (needs the app running / browsers installed)
cd frontend && npm run e2e          # also: e2e:mobile, a11y:audit, visual:test
cd frontend && npm run perf:budget  # dashboard bundle budget check

# Widget
cd widget && npm run typecheck && npm run build && npm run build:budget

# Load tests (k6; see qa/load/README.md)
k6 run qa/load/k6-chat-concurrency.js -e BASE_URL=http://localhost:8000 -e ORG_SLUG=test-org
```

## Deployment

A production-oriented Compose file is provided:

```bash
cd docker
# POSTGRES_PASSWORD, REDIS_PASSWORD, and SECRET_KEY are required; provide
# them (and any integration secrets) via the environment or an .env file
# next to the compose file. The compose file fails fast if they are unset.
docker compose -f docker-compose.prod.yml up --build -d
```

It runs `postgres`, `redis` (password-protected, append-only persistence),
`backend` (migrations + uvicorn), `worker` and `beat` (Celery), `frontend`
(nginx-served build), and an `nginx` reverse proxy. Only nginx publishes
host ports (80, and 443 for when you enable TLS); the backend and frontend
are reachable only on the compose network. Before exposing it:

- Set a strong `SECRET_KEY`, explicit `CORS_ORIGINS`, and real
  `API_BASE_URL`/`FRONTEND_BASE_URL`. The prod compose file passes the
  core variables (database, Redis/Celery, CORS, base URLs, encryption key,
  Stripe, Sentry, VAPID) through to backend/worker/beat; add any others
  your deployment needs (see `.env.example`) to its `environment:` block.
- Terminate TLS at a load balancer/reverse proxy, or enable the commented
  TLS server block in `docker/nginx.prod.conf` with your certificates;
  as shipped, the bundled nginx listens on plain HTTP.
- Use managed/backed-up PostgreSQL and Redis for anything serious, run
  migrations before traffic cutover, and scale API and Celery separately.
- Do **not** run `scripts.seed_dev` or keep the seeded dev accounts.
- Review [docs/SECURITY.md](docs/SECURITY.md) (hardening guidance) and
  [SECURITY.md](SECURITY.md) (vulnerability reporting).

There is also a `railway.json` pointing at `backend/Dockerfile` for
Railway-style deploys; it deploys the backend only (you still need
PostgreSQL, Redis, a Celery worker, and the frontend), and it has not been
verified against a live Railway project.

## Troubleshooting

- **Backend exits with a `SECRET_KEY` error** — in `staging`/`production` the
  key must be set and at least 32 characters (`backend/app/config.py`).
- **Database connection refused from the host** — Compose maps Postgres to
  host port **5433**, not 5432; adjust `DATABASE_URL` accordingly.
- **Frontend loads but API calls fail** — check `frontend/.env`
  (`VITE_API_BASE_URL`, `VITE_SOCKET_URL`) and that the backend origin is in
  `CORS_ORIGINS`.
- **Widget dev page clashes with the frontend** — both default to port 5173;
  start the widget with `npm run dev -- --port 5174`.
- **Celery tasks never run** — confirm a worker is running and
  `CELERY_BROKER_URL` points at Redis (in the prod compose file you must add
  it explicitly).
- **AI/billing/channel features do nothing** — they are inert without the
  corresponding provider credentials listed in Configuration.
- **Health check degraded** — `GET /health` reports database and Redis
  status; `GET /healthz` adds Celery.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for setup,
conventions, and the PR process, [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for
community expectations, and [SUPPORT.md](SUPPORT.md) for where to ask
questions.

## Security

Please report vulnerabilities privately via GitHub's private vulnerability
reporting (repository **Security** tab → **Report a vulnerability**) — see
[SECURITY.md](SECURITY.md). Do not open public issues for security problems.

## License

FlowLyra is released under the [MIT License](LICENSE).
