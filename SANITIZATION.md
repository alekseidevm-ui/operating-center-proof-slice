# Sanitization Notes

This repository is designed for public review.

## Removed

- Real person names.
- Real organization names.
- Contact details.
- Internal URLs.
- Credentials and tokens.
- Formal reference numbers.
- Financial documents.
- Private transcripts.
- Private repository history.
- Dashboard screenshots with account context.

## Replaced With Synthetic Fixtures

- Workspaces are named `Workspace Alpha`, `Workspace Beta`, and `Workspace Gamma`.
- Projects are named `Project North`, `Project Atlas`, and `Project Ledger`.
- Participants are named `Operator`, `Reviewer`, and `External Party`.
- Message destinations are abstract labels such as `external_draft_queue`.
- All identifiers are local demo IDs, not original IDs.

The workflow reliability case also uses synthetic connector responses, record IDs, idempotency
keys, and approval flags. It makes no network calls. Its before/after metrics describe only the
included six-scenario test matrix and must not be presented as client or production results.

## What Remains Real

The control pattern is real:

- every planned action has a risk level;
- risky actions require approval;
- rejected actions are logged and do not execute;
- draft-only external actions are separated from final sending;
- operator corrections update memory;
- audit records are append-only JSON lines.

## Publication Gate

Before publishing or linking this repository, run:

```bash
python3 scripts/scan_public_safety.py
```

The scan must report `PASS`.
