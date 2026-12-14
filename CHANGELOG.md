# Changelog

All notable changes to FlowLyra will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project intends to follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html) once it starts
tagging releases.

## [Unreleased]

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
