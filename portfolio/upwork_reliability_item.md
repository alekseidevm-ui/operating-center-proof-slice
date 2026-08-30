# Upwork portfolio item — owner approved

**Status:** `OWNER_APPROVED`  
**Project type:** synthetic reference implementation; not client work

## Title

AI Workflow Reliability: Catching False Success Before CRM

## Role

Workflow reliability design, test harness, failure handling and audit logging

## Description

An automation can return HTTP 200 and still fail to create the expected CRM record. If the workflow
checks only the status code, the task disappears as “completed” even though the business result
does not exist.

I built a deterministic reference case to reproduce this failure and test the controls needed to
handle it safely.

The six synthetic scenarios cover a normal result, two silent-failure paths, an HTTP error, a
duplicate delivery and a missing approval.

In the baseline implementation, two responses were marked successful without a committed CRM
record. A duplicate was executed again, and an unapproved action reached the connector.

The corrected implementation adds:

- business-result validation instead of status-code-only checks;
- bounded retries;
- dead-letter records and an operator alert;
- idempotency protection;
- an approval gate;
- a replayable audit log.

After the controls were added, the same fixture set produced zero false successes. One transient
failure recovered on retry, two persistent failures were sent to dead-letter, one duplicate was
skipped and one unapproved action was blocked.

The repository includes the simulator, six fixtures, seven automated tests, before/after audit logs
and a machine-readable result file. All data is synthetic, no network calls are made, and this is
presented as a reference implementation rather than a client production claim.

## Skills

Workflow Automation · n8n reliability pattern · API Integration · Error Handling · Testing ·
Audit Logging · Python

## Suggested images

1. `visuals/reliability_case_card.png` — measured before/after result.
2. `visuals/reliability_control_flow.png` — control path and visible failure handling.

## Supporting evidence

- `proof/reliability/summary.md`
- `proof/reliability/results.json`
- `proof/reliability/audit_before.jsonl`
- `proof/reliability/audit_after.jsonl`
- `tests/test_reliability_case.py`
