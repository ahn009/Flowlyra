# FlowLyra — Open Source Readiness Report

Date: 2026-12-14. Branch: `oss/readiness-improvements` (local only, not pushed).
Repository: https://github.com/ahn009/Flowlyra
Audit base: `main` @ `00cc934`.

> This report is committed last on the readiness branch so the maintainer can
> drop it from the pull request if he prefers not to publish it.

## Executive summary

FlowLyra is a substantial multi-tenant customer-support platform (FastAPI +
Socket.IO + Celery, React/TypeScript, embeddable widget, Electron shell, and
Node/Python/PHP SDKs). Phase 1 audited it read-only and scored it **44/100**.
Phase 2 executed the fixes locally after explicit maintainer confirmation.

**Updated readiness score: 80/100** (73/100 at end of Phase 2; +7 after the
maintainer approved and applied the MIT license on 2026-12-14). The remaining
blockers are decisions and external verification, not unknown code problems:
nothing has been pushed, CI has not run on GitHub, Docker was not available for
runtime validation, npm audit was blocked by this VM's registry policy, and no
release has been tagged.

## Baseline vs final verification

Baseline (before fixes, clean proxy environment): backend **145/145 passed**
(144 passed + 1 VM-proxy-caused failure that passed with proxy variables
unset); frontend typecheck/build passed, vitest 1/1 placeholder; widget
typecheck/build passed at 37,967 B gzipped.

Final local verification:

- Backend: **152 passed, 1 failed** in the full coverage run; the single
  failure (`test_shopify_sync_idempotent_no_duplicate_items`) passed when
  rerun alone in a clean proxy environment, matching the baseline VM-proxy
  issue. Effective result: **153/153** including 8 new security regression
  tests. Coverage: **48%** total (`app`, 13,361 statements).
- Frontend: typecheck passed; vitest **1/1**; production build passed.
- Widget: typecheck passed; production build passed; `widget.js` 133.68 kB /
  **38,318 B gzipped**, under the 80 KiB budget.
- YAML: CI, deploy, Dependabot, issue templates, and both Compose files parse.
- Internal documentation links checked: no broken links in the root docs set.
- Ruff: **615 findings** remain, mostly FastAPI `B008` parameter-default style
  (346), import sorting (106), unused imports (55), and stale suppression
  comments (43). Undefined-name/redefinition findings were fixed. CI keeps
  Ruff non-blocking until a baseline/config decision is made.

Unverified: Docker runtime (no Docker on this VM; Compose/Dockerfiles were
statically validated only), GitHub Actions execution, npm audit (registry
policy returned 403 on the audit endpoint), live third-party providers, and
production deployment.

## Cleanup performed

- Untracked `backend/.review_venv` (20,284 files), `.jules/`, `.stitch/`, and
  `REVIEW_REPORT.md`; extended `.gitignore`. Tracked files: **20,704 → 416**
  before adding the new docs/tests. History still contains the venv; the pack
  remains ~82 MiB until the maintainer approves a history purge.
- Deleted the unused root `package.json`/`package-lock.json` (`@livechat/*`
  imported nowhere) and empty `CLAUDE.md`.
- Moved planning/parity/design/phase-15 documents to `docs/planning/` with a
  disclaimer that they are internal and may overclaim; `ROADMAP.md` is the
  public source of truth.
- Rewrote `docs/LEGAL.md` as an honest self-hoster template (no hosted SaaS,
  SOC 2, HIPAA, DPA, or SLA claims; no placeholder contacts) and scrubbed
  `docs/SECURITY.md` claims that were not true.
- Expanded `.env.example` to cover the settings actually read by the backend.

## Security remediation

Audit severity counts were **4 Critical, 9 High, 14 Medium, 8 Low**.

Fixed: **all 4 Critical and all 9 High**, plus most Medium findings.

- C1 portal tokens emailed only, hashed at rest, single active token, explicit
  `ticket_id` for replies.
- C2 SAML requires IdP cert/entity/SSO URL and uses python3-saml strict mode.
- C3 widget socket join requires and verifies the widget session token.
- C4 OAuth/SAML return URLs allowlisted; single-use 60-second exchange code
  replaces tokens in URLs; unverified-email account linking rejected.
- H1 API keys default-denied outside permission-scoped routes; channel
  mutations require `channels.write`.
- H2 plan no longer writable via org update; role grants cannot meet/exceed
  the actor's role; owner protection; membership role sync.
- H3 logout blacklist key namespace fixed, with regression test.
- H4 channel/integration webhooks fail closed; integration webhook requires
  `org_id`, is tenant-scoped, and no longer persists the raw body.
- H5 SSRF guard (public-IP validation, redirect re-validation, size cap) for
  RAG ingest, outbound webhooks, and chatbot HTTP actions. A DNS-rebinding
  TOCTOU window remains and is documented in code.
- H6 forwarded headers trusted only from configured `TRUSTED_PROXIES`.
- H7 channel/integration credentials/config encrypted at rest via
  `EncryptedJSON` + migration `021`; invite/reset/portal tokens hashed;
  password reset revokes refresh families; secret-looking config masked.
- H8 KB HTML sanitized with DOMPurify; widget brand text escaped; popup HTML
  allowlist-sanitized; `custom_js` restricted to owner/admin setters (it still
  executes in visitors' browsers by design — documented residual risk);
  refresh tokens no longer persisted in localStorage.
- H9 org-mandated 2FA uses a restricted enrolment-only token; disable and
  backup-code regeneration require password + TOTP; TOTP replay protection;
  2FA failures count toward lockout; dummy password verification for unknown
  emails; refresh rotation hardened (type/hash/deleted-user/atomic claim).
- Medium fixes include inbound-email shared secret (enforced when configured),
  contact-form HTML escaping, mock OAuth tokens blocked outside dev/test,
  TURN credentials gated by widget session, order lookup requiring
  number+email, chatbot message session binding, upload sniffing/streaming/
  safe filenames, generic error details, explicit CORS methods/headers, CSP
  script `unsafe-inline` removed, and rate limiting failing closed on auth
  paths. Style `unsafe-inline` remains for runtime/Tailwind styles.

Remaining/partial: widget identity is still self-asserted (now marked
unverified and cannot overwrite existing contact fields); inbound-email secret
is opt-in per org; static TURN credentials remain visible to valid session
holders; signup still returns 409 for existing email; Electron and other Low
items were not all addressed. No demo with real customer data should run until
the maintainer reviews this branch, applies a license decision, and verifies
CI/Docker in a real environment.

## History scan, sentinel branch, dependencies

- Git-history secrets scan (pickaxe + gitleaks, venv excluded): clean except
  one hardcoded Giphy API-key fallback in the widget, now removed. Only a
  Slack-shaped fake test fixture and `.env.example` templates were otherwise
  found. The Giphy key should be rotated/revoked if it was ever live. No
  secret values are reproduced here.
- Sentinel branch: already merged via PR #1; its tip is a duplicate empty
  commit. Nothing to incorporate; the maintainer may delete the branch.
- pip-audit before: 7 vulnerable packages / 75 entries. After upgrades and the
  python-jose → PyJWT migration: **no known vulnerabilities** in the audited
  environment. Notable upgrades: FastAPI 0.112 → 0.168, Authlib 1.3.2 → 1.9.1,
  python-multipart 0.0.9 → 0.0.31, python-socketio 5.11.3 → 5.16.2,
  cryptography 43.0.1 → 51.0.1, PyJWT 2.15.1, Stripe pinned at 17.1.0.
- npm audit: blocked on this VM (403 registry policy) for frontend and widget;
  Dependabot is configured to cover this after push.

## Docker and CI

- Prod Compose publishes only nginx; backend/frontend host ports removed;
  `POSTGRES_PASSWORD`, `REDIS_PASSWORD`, and `SECRET_KEY` fail fast when unset;
  Redis requires auth + append-only; Celery worker/beat receive the same env;
  `no-new-privileges` set. Nginx overwrites `X-Forwarded-For`, returns 404 for
  API docs, and includes a commented TLS template (443 does not terminate TLS
  until the operator enables it or terminates at a load balancer).
- Widget image builds and serves statically via unprivileged nginx (dev target
  retained for dev Compose); frontend build receives `VITE_API_BASE_URL`;
  backend images use Python 3.12 with healthchecks; `.dockerignore` excludes
  env files; `railway.json` points at `backend/Dockerfile`.
- `.github/workflows/ci.yml` landed locally: least-privilege
  `contents: read`, concurrency cancellation, backend pytest+coverage,
  frontend typecheck/vitest/build, widget typecheck/build, Ruff non-blocking.
  `deploy.yml` slimmed to deploy-only. Remote execution is unverified and
  workflow files require the maintainer's push.

## Readiness score

| Category | Score | Deductions |
|---|---:|---|
| Documentation | 14/15 | No genuine screenshots; some provider setup remains credential-gated/untested live. |
| Licensing | 9/10 | MIT LICENSE applied with maintainer approval; references consistent. No third-party attribution/NOTICE summary yet. |
| Contributor experience | 9/10 | Templates/guides/Dependabot present; Discussions/labels/settings not applied. |
| Security | 16/20 | Critical/High fixed and regression-tested; residual custom-JS, static TURN, opt-in inbound secret, no external pen test. |
| Code quality | 11/15 | Ruff baseline not clean (615 findings); stubs/spec-only integrations remain, now documented. |
| Testing | 11/15 | Backend suite green with 48% coverage; frontend has one placeholder test; widget has no unit tests. |
| CI/CD | 8/10 | CI landed locally with least privilege; not yet run on GitHub; deploy does not wait for CI. |
| Release | 2/5 | Changelog ready; no tag/release; version strings still inconsistent. |
| **Total** | **80/100** | Community adoption is not scored: there is no evidence of external users/contributors yet, and none is claimed. |

## Maintainer approvals still required

1. ~~License~~ — done 2026-12-14: maintainer approved MIT; `LICENSE` added and
   README/CONTRIBUTING/CHANGELOG/ROADMAP references updated.
2. Push/PR: push `oss/readiness-improvements` (including workflow files) and
   open/review the PR; nothing has been pushed.
3. Repository settings: description, topics, Discussions, private
   vulnerability reporting (required by `SECURITY.md`), Dependabot alerts,
   secret scanning, labels, branch protection requiring CI checks, social
   preview from a genuine screenshot only.
4. History purge of the committed venv (~82 MiB pack) — destructive rewrite,
   needs coordination.
5. First release (suggested `v0.1.0`) only after license + CI green + Docker
   runtime verification; align version strings first.
6. Delete the already-merged sentinel branch if desired.
