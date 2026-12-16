# Changelog

All notable changes to FlowLyra will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project intends to follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) once it starts
tagging releases.

## [Unreleased]

### Documentation

- Corrected the readiness report to reflect the merged `main` branch and
  distinguish verified results from checks blocked by this environment.
- Added a reproducible test guide, isolated Docker verification script, and
  an unpublished release-notes draft. No release has been tagged or published.

### Security

- Updated frontend dependencies and migrated React Router to v7 after the
  registry audit identified vulnerabilities in the previous 6.x line.
- Updated widget Socket.IO/Vite dependencies and migrated its library build
  to Vite 8; removed the unused legacy plugin and a Vite 8 ignored option.
- Frontend and widget npm audits report zero vulnerabilities after these
  changes. Desktop Electron was upgraded from 31.7.7 to 45.7.0 after its audit
  found two high-severity findings; a lockfile was added and its audit is now
  clear. Backend pip-audit found no known vulnerabilities.
- Fixed fresh production database startup by including pgvector, bootstrapping
  an empty schema safely before Alembic upgrades, and aligning redis-py with
  the Celery Redis transport. Worker services now wait for backend health.
- Widget submitted email addresses no longer attach anonymous sessions to
  existing contacts or update their trusted details; identity verification is
  server-controlled. Inbound email fails closed until a sufficiently long
  organization secret is configured. Production/staging TURN requires a
  shared secret and emits one-hour coturn REST credentials. Backend regression
  tests pass as part of the 160-test suite.

### Fixed

- Test fixtures now own the fake Redis server lifecycle, mark its request
  workers daemonized, close per-loop Redis clients, and dispose the SQLAlchemy
  test engine to address the backend test process hanging after completion.
  The complete Python 3.12 suite now exits naturally: 160 passed, 0 failed,
  0 skipped, with 50% measured coverage.
- The agent chat message endpoint now serializes ORM messages with the existing
  response schema. This was found by the new backend conversation workflow,
  which also verifies tenant isolation.
- Playwright now starts its local Vite server when no external base URL is
  configured. The widget test script invokes the Node test file directly so
  all four registered behavior tests execute.
- Ruff findings were reduced from 610 to zero with Ruff 0.17.7. A narrow
  FastAPI dependency-injection configuration handles `Depends`, `Query`, and
  the role dependency; Ruff is now blocking in CI.
- Replaced the placeholder frontend test with authentication-store tests and
  added a dependency-free widget test command for session persistence,
  visit tracking, Socket.IO lifecycle, and configuration validation. The
  frontend's three tests and widget's four tests pass locally. Playwright
  browser checks passed 14 tests with one credential-dependent test skipped;
  live full-stack WebSocket E2E remains incomplete.

### Added

- Open-source readiness documentation: rewritten README verified against the
  codebase, plus CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, SUPPORT, ROADMAP,
  and this changelog.
- GitHub issue templates (bug report, feature request), a pull request
  template, and Dependabot configuration for backend, frontend, widget, and
  GitHub Actions dependencies.

### Changed

- README now states the project's maturity honestly (no tagged release yet),
  and the project is licensed under the MIT License (see `LICENSE`).
- Untracked the committed Python virtualenv and local tooling artifacts;
  moved internal planning documents under `docs/planning/` with a disclaimer.
- Production Compose now publishes only nginx, requires database/Redis/app
  secrets, and passes Celery configuration; widget image serves a production
  build instead of a dev server.
- Upgraded vulnerable backend dependencies and migrated JWT handling from
  python-jose to PyJWT.

### Security

- Ticket-portal tokens are emailed only, hashed at rest, revocable, and no
  longer returned to unauthenticated callers.
- SAML ACS validation now requires a configured IdP certificate and uses
  python3-saml strict mode.
- Widget socket joins require the widget session token.
- OAuth/SAML redirects are allowlisted and use a single-use exchange code
  instead of tokens in the URL.
- Removed a hardcoded Giphy API-key fallback from the widget; GIF search now
  requires an organization-configured key.
- API keys are default-denied outside permission-scoped routes; logout
  revocation, role/plan escalation, webhook fail-open paths, SSRF targets,
  forwarded-header trust, plaintext credential storage, 2FA enrolment, and
  stored-XSS surfaces were hardened.

### Breaking changes

- Portal replies must include `ticket_id`.
- OAuth/SAML callbacks receive `?code=` and must exchange it at
  `POST /api/v1/auth/exchange`; legacy token query parameters are ignored.
- Integration webhooks require `org_id`; channel/integration webhooks fail
  closed when their secret is not configured.
- API keys no longer work on routes without a declared permission scope.
- Widget order lookup requires both order number and email; chatbot messages
  require `org_slug` and `session_token`; TURN credentials require a valid
  widget session.

<!--
No versions have been released or tagged yet, so there are no release
entries below. The first tagged release should move the relevant
[Unreleased] items into a versioned section, e.g.:

## [0.1.0] - YYYY-MM-DD

### Added
- ...
-->
