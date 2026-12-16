# FlowLyra Open Source Readiness Report

Verification date: 2026-12-16

Repository: [ahn009/Flowlyra](https://github.com/ahn009/Flowlyra)

Source baseline: `main` at `46f32f6`

Verified stabilization commit: `71a5036` on
`stabilization/final-blocker-resolution` (pushed to origin).

## Summary

This verification resolved the backend test process hang, fixed a chat message
serialization defect found by the new integration workflow, completed Ruff
remediation, and exercised the local frontend and widget checks. The project is
**not release-ready**: current remote CI could not be checked, historical
database upgrades were not verified, backend coverage remains 50%, and external
credential/provider configuration still needs maintainer review.

The existing local changes were preserved and pushed on the separate
stabilization branch. `main`, repository settings, tags, and releases were not
changed. A pull request could not be created because GitHub API access failed;
see the remote status below.

## Verification results

### Backend

- Installed `backend/requirements.txt` and `backend/requirements-dev.txt` in a
  disposable Python 3.12 Docker container. The repository source was mounted
  read-only; test database, coverage data, and caches were kept under `/tmp`.
- Full command completed with exit code **0**: **160 passed, 0 failed,
  0 skipped** in 88.62 seconds. Pytest terminated naturally.
- Coverage: **50%** (13,443 statements; 6,740 missed). The prior measured
  baseline was **48%** (13,368 statements; 6,898 missed).
- The suite includes the security regression tests and a backend workflow test
  for login, widget initialization, visitor conversation creation, agent
  response, message retrieval, and cross-tenant access denial. Socket.IO
  delivery methods are mocked in that workflow; it is not a browser-to-server
  end-to-end test of a live WebSocket deployment.
- The workflow exposed that the chat messages endpoint returned ORM objects
  without a response schema. It now serializes with the existing `MessageOut`
  schema. Inbound-created tickets also receive a ticket number compatible with
  SQLite tests and the existing service behavior.
- The fake Redis test server now has explicit session teardown; its worker
  threads do not block server close. Test Redis clients and the SQLAlchemy
  engine are closed. The complete process exited successfully without forced
  termination.
- Ruff baseline: **610 findings** using Ruff 0.17.7 before remediation. After
  safe automated fixes and manual fixes, the final `ruff check app tests`
  exited **0** with **0 findings**. The config treats only FastAPI dependency
  marker calls (`Depends`, `Query`, and the role dependency) as immutable for
  B008. Ruff is now a blocking CI step.
- Pytest emitted two dependency/framework deprecation warnings (`crypt` and a
  Starlette 422 constant); neither affected the exit status.

### Frontend, widget, and browser checks

- Frontend: typecheck, 3 Vitest tests, and production build passed. The build
  emits an ambiguous Tailwind utility warning.
- Playwright Chromium public/accessibility/visual checks: **14 passed,
  1 skipped**. The skipped case requires authenticated E2E credentials, which
  were not configured. The test suite exposed and fixed a login input width
  regression and corrected an outdated pricing-plan expectation.
- Widget: 4 Node unit tests, typecheck, production build, and bundle budget
  passed. Bundle: **130.62 kB** (**37.32 kB gzip**), within the configured
  80 KiB gzip budget.
- The Playwright run used installed system Chrome with video disabled because
  the environment's Playwright FFmpeg support was unavailable.

### Docker, database, and dependencies

- Production Compose fresh-database verification passed in the existing
  isolated run: images built, Postgres/pgvector and Redis became healthy,
  backend health returned HTTP 200, and worker/beat services started. Only
  the unique disposable project resources were removed.
- Existing-schema migration upgrades and preservation of historical data were
  **not tested**. The repository contains 21 sequential Alembic revisions but
  does not define supported schema snapshots or a historical support matrix.
  No production database was accessed.
- Previously completed npm audits reported zero vulnerabilities for frontend,
  widget, desktop, and Node SDK; the Python `pip-audit` reported no known
  vulnerabilities. No dependency files changed after those audit results.
  A fresh release-time audit remains appropriate.
- Existing dependency changes include frontend/router/build updates, widget
  Socket.IO/Vite changes, Electron 45.7.0 with a lockfile, and redis-py 6.2.0.
  These were not merged from remote Dependabot PRs.

### GitHub and remote state

- Authenticated GitHub inspection is currently blocked: `gh auth status`
  reports the configured `ahn009` token is invalid. Latest known remote data is
  historical: main CI run **49367618234** for `46f32f6` was cancelled during
  backend pytest; frontend/widget jobs passed. Deploy run **49367618267** built
  images but skipped image push and deployment.
- `git push` succeeded for `stabilization/final-blocker-resolution`; a remote
  ref check confirmed commit `71a5036` and that `main` remains at `46f32f6`.
  `gh pr create` and later GitHub API checks failed with API connection/DNS
  errors. No PR was created, so no CI run for this branch is available to
  report.
- Current CI, open Dependabot PRs, alerts, and repository security/ruleset
  settings remain unverified. No current CI result is claimed.

## Security changes and owner actions

Local code now prevents unverified widget visitor claims from attaching to
existing contacts, scopes identity updates to the organization, fails closed
for inbound email without an organization secret, and issues short-lived
coturn REST credentials from a production TURN shared secret. Tests exercise
the relevant visitor, tenant, email-secret, and TURN paths.

Maintainers still need to configure/rotate any exposed provider credentials
through the provider console, set production inbound-email and TURN secrets,
and review the private, ignored local remediation report. Rotation was not
attempted. Detailed unresolved security notes are not included in this public
report.

## Readiness score

The same internal 100-point rubric is used; points reflect current evidence.

| Category | Score | Basis |
|---|---:|---|
| Documentation | 12/15 | Core contributor and security docs exist; historical upgrade and owner deployment evidence remain incomplete. |
| Licensing | 10/10 | MIT license is present. |
| Contributor experience | 8/10 | Contribution instructions and issue/PR templates exist; remote repository settings are unavailable. |
| Security | 15/20 | Local identity, email-secret, and TURN protections are tested; external credential configuration and remote alerts/settings need owner review. |
| Code quality | 12/15 | Ruff 0.17.7 has zero findings under the narrow FastAPI dependency configuration; broader maintainability work remains. |
| Automated testing | 13/15 | Backend 160 tests pass at 50%; frontend/widget checks and browser smoke checks pass, but coverage is below target and live full-stack E2E is incomplete. |
| CI/CD | 3/10 | Ruff is now blocking locally in workflow config; remote workflow state cannot be verified and deployment was not performed. |
| Release management | 2/5 | Draft notes and changelog exist; no release or tag, and required gates remain open. |
| **Total** | **75/100** | Evidence-based local improvement; not a release approval. |

## Release gate

**Not ready to release.** Outstanding gates include successful remote CI on the
stabilization changes, migration-upgrade verification against supported
historical schemas, owner review of provider secrets and repository settings,
complete dependency PR review, and improved backend coverage. The local
backend workflow is an integration test with mocked socket transport; a live
full-stack workflow is still needed.

## Maintainer actions

1. Reauthenticate GitHub CLI with `gh auth login -h github.com`, then inspect
   `gh run list --repo ahn009/Flowlyra` and `gh pr list --repo ahn009/Flowlyra
   --state open`. Review each dependency diff and its CI before merging.
2. Open a pull request against `main` at
   <https://github.com/ahn009/Flowlyra/pull/new/stabilization/final-blocker-resolution>,
   then require and monitor CI checks. The branch is already pushed; PR
   creation failed because GitHub API DNS was unavailable.
3. Review GitHub Security settings for dependency graph, Dependabot alerts and
   updates, private vulnerability reporting, secret scanning/push protection
   where supported, and proportional branch rules. No remote settings were
   changed.
4. On a Docker/PostgreSQL host, create disposable copies of each explicitly
   supported historical schema, migrate to head, and verify representative
   data preservation and restart behavior.
5. Configure production inbound email and TURN secrets, verify coturn REST
   compatibility in the target deployment, and rotate any confidential active
   exposed credential through its provider.
6. Run fresh dependency audits and complete live browser/WebSocket E2E checks
   before considering a release. Do not publish until the owner approves it.
