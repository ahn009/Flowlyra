# Contributing to FlowLyra

Thanks for your interest in contributing. This guide covers how to set up a
development environment, the conventions used in this codebase, and how
changes get reviewed and merged.

Please also read the [Code of Conduct](CODE_OF_CONDUCT.md). For security
issues, do **not** open a public issue or PR — follow [SECURITY.md](SECURITY.md).

> Note: FlowLyra is licensed under the [MIT License](LICENSE). By submitting
> a contribution you agree it will be distributed under the same license.

## Development setup

The fastest path is Docker Compose (see the README's Quick Start):

```bash
cp .env.example .env
cd docker
docker compose up --build
```

For working on one part of the stack, run services directly. You need
PostgreSQL 15 and Redis 7 (the Compose `postgres`/`redis` services work;
Postgres is on host port 5433).

**Backend** (Python 3.11+):

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
alembic upgrade head
python -m scripts.seed_dev   # local dev data only; seeded login in README
uvicorn app.main:app --reload --port 8000
```

**Frontend** (Node.js 20.19+):

```bash
cd frontend
cp .env.example .env
npm install
npm run dev            # http://localhost:5173
```

**Widget** (Node.js 20.19+):

```bash
cd widget
npm install
npm run dev -- --port 5174
```

## Repository structure

```text
backend/app/api/        FastAPI routers, mounted under /api/v1 in app/main.py
backend/app/models/     SQLAlchemy models
backend/app/services/   Business logic used by the routers
backend/app/channels/   Channel adapters (email, WhatsApp, Telegram, ...)
backend/app/integrations/ Third-party integration adapters
backend/app/middleware/ Auth, tenant, CSRF, rate-limit, CORS, audit, headers
backend/app/workers/    Celery app and tasks
backend/migrations/     Alembic migrations (versions/ is append-only)
backend/tests/          pytest suite
frontend/src/pages/     Route-level pages (routing in frontend/src/App.tsx)
frontend/src/components/ Shared UI components
frontend/src/stores/    Zustand stores
frontend/src/services/  API/socket client code
frontend/e2e/           Playwright specs
widget/src/             Embeddable widget (vanilla TypeScript)
desktop/                Electron shell
sdk/                    Node / Python / PHP platform-API clients
docker/                 Compose files and nginx config
qa/load/                k6 load tests
docs/                   Security/legal/ops documentation
```

## Coding conventions

These reflect what is already in the codebase; match the style of the file
you are editing.

### Python (backend)

- Python 3.11, type hints on function signatures, `async`/`await` for I/O.
- FastAPI routers stay thin: request/response shapes in `app/schemas/`,
  business logic in `app/services/`, persistence in `app/models/`.
- All tenant-owned queries must be scoped by organization — multi-tenancy is
  a security boundary, not a filter you can forget. Add/extend tenant
  isolation tests when touching data access.
- Configuration goes through `app/config.py` settings (environment
  variables), never hard-coded secrets or URLs. New settings should also be
  documented in `.env.example` and the README table.
- `ruff` is in `requirements-dev.txt`, but there is no ruff config in the
  repo yet, so there is no enforced lint gate. Keep imports sorted/grouped
  and lines reasonable; run `ruff check app tests` locally if you like, and
  don't reformat unrelated files.
- Schema changes require an Alembic migration
  (`alembic revision --autogenerate -m "..."`), reviewed by hand before
  committing — autogenerate misses things like server defaults and renames.

### TypeScript (frontend & widget)

- TypeScript strict mode (`frontend/tsconfig.json`); `npm run typecheck`
  must pass. Avoid `any` — model API payloads with types.
- Frontend: React function components, React Router routes declared in
  `frontend/src/App.tsx`, server state via TanStack Query, client state via
  Zustand stores, styling with Tailwind utility classes.
- Widget: vanilla TypeScript DOM code, no framework; keep the bundle small
  (`npm run build:budget` enforces a gzip budget).
- There is currently no ESLint/Prettier config in the repo. Match existing
  formatting (2-space indent, double quotes, semicolons) and don't reformat
  unrelated files.

### General

- No secrets, real credentials, or personal data in code, tests, fixtures,
  or docs. Use placeholders (`example.com`, `your-org-slug`, empty strings).
- Don't claim features work with third-party providers unless you tested
  against that provider; mark partial/experimental work honestly in docs.

## Branching

- Branch from `main`: `feature/<short-name>`, `fix/<short-name>`,
  `docs/<short-name>`, or `chore/<short-name>`.
- Open pull requests against `main`. Keep PRs focused — one logical change
  per PR; split refactors from behavior changes.

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```text
feat(inbox): add bulk assign
fix(widget): reconnect socket after token refresh
docs(readme): correct widget dev port
chore(deps): bump axios
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`.
Write the subject in the imperative mood and explain the *why* in the body
when it isn't obvious.

## Testing requirements

Run the checks for every area you touch, and say in the PR what you ran:

```bash
cd backend && pytest -q                       # needs Postgres + Redis
cd frontend && npm test && npm run typecheck && npm run build
cd widget && npm run typecheck && npm run build
```

- New backend behavior needs pytest coverage in `backend/tests/`
  (especially auth, tenant isolation, and anything touching money or
  permissions).
- New frontend logic needs Vitest coverage where practical; user-facing
  flows may need a Playwright spec in `frontend/e2e/`.
- Bug fixes should include a regression test that fails without the fix.

## Bug reports

Use the **Bug report** issue template. Include: what you expected, what
happened, steps to reproduce, your setup (Docker or local, OS, versions),
and relevant logs with secrets redacted. Search existing issues first to
avoid duplicates.

## Feature proposals

Use the **Feature request** issue template. Describe the problem first, then
the proposed solution and alternatives you considered. For large changes,
open an issue to discuss before writing code — it saves everyone time if the
direction needs adjusting.

## Pull request process

1. Fork/branch, implement, and run the relevant tests above.
2. Fill in the PR template: summary, related issue, testing done,
   screenshots for UI changes, and any migration/config changes.
3. A maintainer reviews; expect questions about tenant isolation, security,
   and test coverage. Address feedback with additional commits (don't
   force-push away review context unless asked).
4. Once approved and checks pass, a maintainer merges. Please don't merge
   your own PR without approval.

Review expectations: be responsive, keep discussion technical and kind, and
remember reviewers may ask for smaller PRs. There is no guaranteed review
timeline — this is a small project.

## Good first contributions

See the "Contribution opportunities" section of [ROADMAP.md](ROADMAP.md) —
documentation fixes, test coverage, and accessibility improvements are
genuinely useful here.
