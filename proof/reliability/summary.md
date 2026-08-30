# Reliability case results

All fixtures are synthetic. The run makes no network calls and changes no external system.

## Test matrix

- Scenarios: **6**
- Normal success
- HTTP 200 without a committed record, then recovery
- Persistent HTTP 200 without a committed record
- Repeated HTTP error
- Duplicate delivery
- Missing human approval

## Before: status-code-only workflow

- False successes: **2**
- Duplicate executions: **1**
- Approval bypasses: **1**

## After: reliability controls

- False successes: **0**
- Recovered by retry: **1**
- Sent to dead-letter with an operator alert: **2**
- Duplicate deliveries skipped: **1**
- Unapproved actions blocked: **1**

## Controls added

1. Validate the business receipt, not only HTTP status.
2. Retry a bounded number of times.
3. Create a dead-letter record and operator alert after exhaustion.
4. Use an idempotency key to prevent duplicate execution.
5. Require approval before the connector is called.
6. Write an audit event for every decision.
