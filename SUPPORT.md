# Support

FlowLyra is a small, maintainer-led project. There is no paid support, SLA,
or guaranteed response time — but questions and bug reports are welcome
through GitHub.

## Where to ask

- **Bug reports** — open a GitHub issue using the Bug report template.
- **Feature requests** — open a GitHub issue using the Feature request
  template.
- **Usage questions** — check the [README](README.md) first (setup,
  configuration, troubleshooting). If that doesn't answer it, open a GitHub
  issue describing what you're trying to do. If GitHub Discussions is enabled
  for this repository, prefer Discussions for open-ended questions; if it
  isn't, an issue is fine.
- **Security vulnerabilities** — never in public. Use GitHub private
  vulnerability reporting as described in [SECURITY.md](SECURITY.md).
- **Code of conduct concerns** — contact the maintainer via GitHub
  ([github.com/ahn009](https://github.com/ahn009)), see
  [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## What to include

To get a useful answer, include:

- What you're trying to do and what happened instead.
- How you're running FlowLyra (Docker Compose or local services), OS, and
  Python/Node versions.
- The exact commands you ran and the relevant log output — with secrets,
  tokens, and personal data redacted.
- For frontend/widget issues: browser and version, and a screenshot if it's
  a visual problem.

## Before you ask

- Confirm your `.env` matches `.env.example` / `frontend/.env.example` and
  that `DATABASE_URL` uses the right Postgres port (5433 from the host with
  the dev Compose file).
- Check `GET /health` on the backend for database/Redis status.
- Search existing issues — your question may already be answered.
