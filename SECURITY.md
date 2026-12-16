# Security Policy

## Supported versions

FlowLyra has not had a tagged release yet. Security fixes are applied to the
latest `main` branch only; there are no supported release branches. If you
run FlowLyra, track `main` (or a commit you have reviewed) and update
promptly when security fixes land.

| Version | Supported |
| --- | --- |
| Latest `main` | Yes |
| Older commits / forks | No |

## Reporting a vulnerability

Please report security vulnerabilities **privately** using GitHub's private
vulnerability reporting, when it is enabled for the repository:

1. Go to the repository's **Security** tab.
2. Choose **Report a vulnerability**.
3. Fill in the advisory form with the details below.

Repository owners should enable private vulnerability reporting in the
repository's **Settings → Code security and analysis**. Its current remote
setting could not be verified during the 2026-12-15 review. If the private
report option is unavailable, contact the maintainer privately through their
GitHub profile; do not file a public issue or PR.

Do not open a public issue, pull request, or discussion for a security
problem, and please do not disclose it publicly until a fix is available.

### What to include

- A description of the vulnerability and its impact (e.g. cross-tenant data
  access, authentication bypass, stored XSS in the widget).
- The affected component (backend API, frontend, widget, SDK, Docker setup)
  and, if known, the file/endpoint involved.
- Steps to reproduce, ideally against a local Docker Compose setup with the
  seeded `test-org` data — never test against deployments you don't own.
- Any proof-of-concept code or requests, with real secrets/tokens redacted.
- Your suggested fix, if you have one.

## Response expectations

This is a small, maintainer-led project, so timelines are best-effort rather
than guaranteed:

- We aim to acknowledge reports within a few days.
- Valid reports will be investigated, fixed on `main`, and credited to the
  reporter in the fix commit/advisory unless you ask to remain anonymous.
- If a report is not accepted as a vulnerability, we will explain why.

Please give us a reasonable window to ship a fix before public disclosure.

## Scope

In scope: the code in this repository — `backend/`, `frontend/`, `widget/`,
`desktop/`, `sdk/`, and the Docker/Compose configuration.

Out of scope: third-party services FlowLyra integrates with (report those to
the provider), vulnerabilities that require already-compromised credentials
or physical access, and denial-of-service findings against your own local
setup. The seeded development accounts (`admin@flowlyra.dev` etc.) are
documented local-dev credentials, not a vulnerability — but if you find them
reachable in a deployment, that deployment is misconfigured.

## Hardening your deployment

Operational hardening guidance (TLS, rate limiting at the edge, encryption
at rest, SAML/SCIM, retention, incident response) lives in
[docs/SECURITY.md](docs/SECURITY.md). At minimum: set a strong `SECRET_KEY`,
`ENVIRONMENT=production`, explicit `CORS_ORIGINS`, terminate TLS at your
proxy, and never run the dev seed script outside local development.
