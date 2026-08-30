# 90-second Loom script — workflow reliability case

**Status:** draft; record only after owner approval

## 0–15 seconds — problem

“This workflow receives HTTP 200, so the baseline version marks the task completed. But the response
does not contain a committed CRM record. The workflow looks green while the business action never
happened.”

Show `silent-failure-persists` in `data/reliability_scenarios.json`.

## 15–35 seconds — before

“The baseline checks only the transport status. In the six-scenario test matrix it creates two false
successes. It also repeats one duplicate delivery and lets one unapproved action reach the connector.”

Show `proof/reliability/audit_before.jsonl` and the red side of the result card.

## 35–65 seconds — controls

“The corrected path checks the business receipt, not only HTTP. It requires a committed record ID,
retries a bounded number of times, sends persistent failures to dead-letter, checks an idempotency
key and blocks the connector until approval exists.”

Show the After flow in `docs/reliability_case.md`.

## 65–82 seconds — evidence

“The same fixtures now produce zero false successes. One transient failure recovers on the second
attempt, two persistent failures become visible dead-letter records, the duplicate is skipped and
the unapproved action is blocked. Seven automated tests verify those paths.”

Show the test command and `proof/reliability/summary.md`.

## 82–90 seconds — boundary

“This is a synthetic reference implementation, not a client production claim. The pattern maps to
n8n or Claude integrations where a green API response is not enough to prove the real action was
completed.”
