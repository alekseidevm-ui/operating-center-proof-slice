# AI Workflow Reliability: detecting false success before CRM

## Business problem

An automation can receive HTTP `200` and still fail to create the expected CRM record. A workflow
that checks only the status code reports success, removes the item from the queue and leaves the
operator with no visible error.

This case reproduces that failure with synthetic fixtures and compares two implementations:

- **Before:** mark every HTTP `2xx` response as completed.
- **After:** require a committed business receipt, retry, dead-letter persistent failures, prevent
  duplicates and block actions without approval.

This is a reference implementation, not a client production claim. It makes no network calls and
does not use private data.

## Reproduce it

```bash
python3 scripts/reliability_case.py
python3 -m unittest discover -s tests -v
```

Generated evidence is written to `proof/reliability/`:

- `results.json` — machine-readable before/after outcomes and metrics;
- `audit_before.jsonl` — status-code-only decisions;
- `audit_after.jsonl` — attempts, validation failures, recovery, dead-letter and approval events;
- `summary.md` — human-readable result.

## Test matrix

| Scenario | Before | After |
|---|---|---|
| Valid committed result | Completed | Completed after receipt validation |
| HTTP 200, missing receipt, then success | False success | Retry, then verified completion |
| Repeated HTTP 200, missing receipt | False success | Dead-letter plus operator alert |
| Repeated HTTP 503 | Generic failure | Bounded retries, then dead-letter |
| Duplicate delivery | Connector called again | Skipped using idempotency key |
| Missing approval | Connector called | Blocked before connector call |

## Before

```text
Trigger -> connector -> HTTP 2xx? -> completed
                            |
                            +-- No check that a CRM record exists
```

## After

```text
Trigger
  -> approval gate
  -> idempotency check
  -> connector
  -> validate committed record_id
       -> valid: complete + audit
       -> invalid: bounded retry
                    -> valid: recover + audit
                    -> exhausted: dead-letter + operator alert
```

## What is proven

The deterministic six-scenario run demonstrates that the added controls:

- reduce false success in this fixture set from two cases to zero;
- recover one transient silent failure on the second attempt;
- create explicit dead-letter records for two persistent failures;
- skip one duplicate delivery;
- block one unapproved action;
- record every decision in a replayable audit log.

These numbers describe only the included synthetic test matrix. They are not production uptime,
client savings or universal reliability claims.

## Mapping to n8n or Claude integrations

The same control pattern maps to an n8n workflow using an approval node, an idempotency store,
the connector response, an IF/Code validation step, bounded retry, an error workflow and a durable
dead-letter destination. For a Claude integration, the validated business result remains separate
from the model response: a plausible model answer is not evidence that the downstream action was
committed.
