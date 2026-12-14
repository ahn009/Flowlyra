## Summary

<!-- What does this PR change, and why? Link related issues: Fixes #123 -->

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Refactor / cleanup (no behavior change)
- [ ] Documentation
- [ ] Tests
- [ ] CI / tooling / dependencies

## Changes

<!-- Bullet list of the main changes. Call out anything reviewers should look at closely. -->

## Testing

<!-- What did you actually run? Paste commands and results. -->

- [ ] `cd backend && pytest -q`
- [ ] `cd frontend && npm test && npm run typecheck && npm run build`
- [ ] `cd widget && npm run typecheck && npm run build`
- [ ] Manual verification (describe below)

## Screenshots (UI changes)

<!-- Before/after screenshots or recordings for any visual change. -->

## Checklist

- [ ] PR is focused on one logical change
- [ ] New behavior has test coverage (or I've explained why not)
- [ ] Tenant isolation considered for any data-access change
- [ ] No secrets, real credentials, or personal data added
- [ ] Database changes include an Alembic migration (reviewed by hand)
- [ ] New config/env vars documented in `.env.example` and the README
- [ ] Docs updated where behavior changed
- [ ] Commit messages follow Conventional Commits
