# FlowLyra Roadmap

This roadmap describes where FlowLyra actually is and where it's headed. It
is intentionally conservative: items are only listed as "stable" if the code
exists in this repository today, and anything that needs third-party
credentials or hasn't been exercised end-to-end is marked partial.

Detailed historical planning documents remain in the repo under
[`docs/planning/`](docs/planning/) for reference. They were written as
internal parity checklists and overstate completeness in places — treat this
file as the public source of truth.

## Current state (no tagged release yet; last repository review 2026-12-15)

Implemented and usable in a local/self-hosted setup:

- Real-time visitor↔agent chat over Socket.IO with an embeddable widget
  (pre-chat, offline, and CSAT forms), public chat page, and agent inbox
  with assignment, transfer, notes, tags, archives, and convert-to-ticket.
- Ticketing with comments and workflow endpoints; contacts; teams; canned
  responses; routing rules; proactive triggers.
- Knowledge base with admin management and public KB pages; chatbot
  configuration and AI knowledge sources.
- Multi-tenant organizations with JWT auth (access + refresh), invites,
  password reset, RBAC, audit logs, rate limiting, CSRF protection, dynamic
  CORS, and security headers.
- Analytics/reporting endpoints and dashboard, scheduled reports.
- Developer platform: scoped API keys, outbound webhooks, `/api/v1/platform/*`
  API, and source-only Node/Python/PHP SDKs.
- Alembic migrations (21 revisions), Docker Compose dev stack, pytest /
  Vitest / Playwright test suites, k6 load-test scripts.

Partial or experimental (code present, needs credentials and/or hardening):

- AI assistance (OpenAI/Anthropic reply suggestions, summarization,
  sentiment, RAG) — inert without provider API keys.
- Channel adapters: email, WhatsApp, Messenger, Telegram, SMS/Twilio.
- Integrations: Slack, HubSpot, Salesforce, Shopify, Zapier, Stripe,
  Google Analytics.
- Stripe billing/subscriptions (needs keys + price IDs; no live-mode
  verification claimed).
- Enterprise security paths: SAML, SCIM, OAuth providers, 2FA, CAPTCHA,
  IP allowlists, retention, push notifications, WebRTC voice/video settings.
- E-commerce foundations, engagement campaigns/goals depth, "gaps"/"polish"
  parity endpoints, Electron desktop shell (thin wrapper, not packaged).

## Short term

- **License: done.** FlowLyra is MIT-licensed (see `LICENSE`). This was the main
  blocker to calling FlowLyra open source.
- Verify the latest GitHub Actions runs and make CI the required main-branch
  release gate. The workflow files exist, but remote status could not be
  confirmed during the 2026-12-15 review.
- Establish a current backend Ruff baseline and make the check blocking once
  legitimate findings are resolved; the prior report recorded 615 findings.
- Run fresh backend, frontend, and widget checks and capture measured test
  counts and coverage before setting release criteria.
- Refresh npm/pip audits at release time and review open Dependabot updates
  independently.
- Test Alembic upgrades from supported existing schema snapshots on disposable
  databases; fresh production Compose bootstrap has been verified.
- Address the visitor identity, inbound-email secret, and time-limited TURN
  credential follow-ups documented in the maintainer's private report.
- Reassess a first `0.1.0` release only after the release gates in
  [RELEASE_NOTES.md](RELEASE_NOTES.md) are met.

## Medium term

- Harden and document the channel adapters and top integrations against real
  provider sandboxes, with per-integration setup guides.
- Verify Stripe billing end-to-end in test mode (checkout, webhooks, plan
  gating, seat limits) and document the operator setup.
- Publish the SDKs to their registries (npm, PyPI, Packagist) with versioned
  releases, or explicitly keep them source-only.
- Expand automated test coverage: tenant-isolation probes across routers,
  widget end-to-end flows, and Playwright coverage of core agent journeys.
- Accessibility audit of the agent workspace and widget (keyboard navigation,
  focus management, contrast), building on the existing a11y Playwright spec.
- Operational polish: structured-logging defaults, backup/restore guide
  verification, and a tested production deployment recipe.

## Long term

- Deeper AI workflows (drafting, auto-tagging, knowledge-gap detection) with
  clear human-in-the-loop controls.
- Mobile/PWA experience for agents beyond the current push-notification
  configuration.
- Marketplace-style integration directory with health checks and logs.
- Multi-region / high-availability deployment guidance for larger
  self-hosters.

## Known limitations

- No tagged release yet (see Short term).
- Several features are configuration-gated stubs until real third-party
  credentials are supplied; there is no hosted demo to try them against.
- Existing-schema migration upgrades remain unverified; a disposable fresh
  production Compose verification script is provided at
  `scripts/verify-docker.sh`.
- Planning/report files in the repo root (parity roadmaps, gap reports,
  review documents) are historical and may contradict the current code.

## Contribution opportunities

Genuine, scoped ways to help right now:

- **Documentation** — per-integration setup guides, troubleshooting entries
  from real setup attempts, correcting anything in the README that doesn't
  match your experience.
- **Tests** — backend tests for under-covered routers, tenant-isolation
  cases, frontend unit tests beyond the current smoke test, Playwright specs
  for inbox/ticket flows.
- **Accessibility** — run the a11y audit, fix findings in the workspace and
  widget, add keyboard/focus improvements.
- **Small fixes** — widget dev-port default, `.env.example` completeness,
  production Compose env pass-through, removing stale planning claims.
- **Config/tooling** — ruff/ESLint/Prettier configs plus CI wiring.

See [CONTRIBUTING.md](CONTRIBUTING.md) to get started. Issues labelled
`good first issue` (when present) are a good entry point; if none are
labelled yet, the items above are all fair game — open an issue first for
anything non-trivial.
