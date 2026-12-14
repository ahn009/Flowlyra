# Legal & compliance — operator templates

FlowLyra is **self-hosted software**. There is no hosted FlowLyra service,
no FlowLyra-operated data processing, and no compliance attestation
(SOC 2, HIPAA, or otherwise) held by the project. If you deploy FlowLyra,
**you** are the operator and, for your visitors' and customers' data,
typically the data controller. Your legal, privacy, and compliance
obligations are yours.

This file is a starting-point template for operators drafting their own
public legal pages. It is not legal advice, and nothing here describes a
service the project provides. Adapt every section with your own counsel
before publishing.

Internal planning material that previously lived alongside this file
(including SOC 2 / HIPAA preparation notes) is under
[`docs/planning/`](planning/) and is not an attestation of anything.

---

## Privacy notice (template)

A deployment of FlowLyra typically processes, on behalf of the operating
organization:

- Visitor identifiers: IP address, user-agent, referrer URL, session token.
- Optional contact data: name, email, phone — only when supplied by the
  visitor or pushed via the JS API.
- Conversation contents: messages, attachments, and reaction metadata.
- Agent activity: login timestamps, role changes, audit log entries.

Operators should state their own retention periods (FlowLyra supports a
per-organization retention policy under Admin → Security → Retention) and
how data subjects can request export or erasure. FlowLyra provides
endpoints an operator can use to fulfil such requests
(`POST /api/v1/security/data-exports`,
`POST /api/v1/security/contacts/{id}/erase`); whether and how they are
offered is the operator's decision.

## Data processing (template)

If you process personal data for others using FlowLyra, you will need your
own data processing agreements with your customers and your own list of
subprocessors (your hosting, email, and AI providers, as configured).
The project provides no DPA and maintains no subprocessor list, because it
does not process your data.

## Terms (template)

Operators offering FlowLyra-based support to their own customers should
publish their own terms covering acceptable use, availability, and
liability. The project offers no service-level agreement; uptime of a
deployment is determined by the operator's infrastructure.

The software itself is provided without warranty; see the project license
once applied (see the README's license section for current status).
