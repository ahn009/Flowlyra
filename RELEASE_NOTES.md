# FlowLyra 0.1.0 — draft, not published

**Status:** Release candidate checklist is incomplete. This draft is not an
announcement that a release is available.

## Intended scope

The first version would provide the self-hosted FlowLyra application: a
FastAPI backend, React agent workspace, embeddable chat widget, PostgreSQL,
Redis, and Node/Python/PHP source SDKs.

## Highlights

- Visitor-to-agent real-time chat, inbox workflows, and ticketing.
- Knowledge base and optional AI-assisted agent tools.
- Organization-scoped accounts, roles, API keys, and webhooks.
- Docker Compose development and production configurations.

## Before publishing

- Confirm current main-branch GitHub Actions success and require the checks for
  release changes.
- Record passing backend, frontend, and widget tests/builds plus measured
  coverage; run E2E workflows. Current local evidence: backend 160 passed at
  50% coverage, frontend 3 tests/build passed, widget 4 tests/build passed,
  and Playwright 14 passed / 1 credential-dependent test skipped. Ruff 0.17.7
  reports zero findings.
- Review open dependency update PRs and refresh the Python audit at release
  time.
- Verify isolated Docker startup and fresh-database bootstrap with
  `scripts/verify-docker.sh`; test upgrades from supported existing schemas.
- Review unresolved security configuration and identity items in the private
  maintainer report.
- Align application/package versions and verify installation and upgrade
  instructions.
- Obtain repository owner approval before tagging or publishing.

## Known limitations to carry into release notes

- Channel, billing, integration, AI, and enterprise features may need external
  credentials and have not all been tested against provider sandboxes.
- Fresh-database production Compose startup and previous JavaScript/Python
  dependency audits are verified. Historical-schema migrations, remote CI
  completion, and live full-stack WebSocket E2E are still unverified. Backend
  coverage is 50% and does not meet the 80% target.
- No compatibility or availability guarantee is implied by this draft.
- The desktop shell now uses Electron 45.7.0; Electron 45 requires macOS 12+
  and no longer publishes Windows 32-bit or Linux ARM binaries. Desktop GUI
  startup remains unverified.

## Installation and upgrade

Use the Docker Compose instructions in `README.md` after the release gate is
complete. No release-specific upgrade path has been verified yet. Existing
self-hosters should back up their database and review all Alembic migrations
before upgrading.
