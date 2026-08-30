# Reliability case claim ledger

| Public claim | Evidence | Status | Boundary |
|---|---|---|---|
| Six scenarios are replayable | `data/reliability_scenarios.json`; test output | Verified | Synthetic fixtures only |
| Status-code-only logic produces two false successes | `proof/reliability/results.json`; tests | Verified | This test matrix only |
| Reliable path produces zero false successes | `proof/reliability/results.json`; tests | Verified | This test matrix only |
| One silent failure recovers on retry | `audit_after.jsonl`; `test_reliable_retries_and_recovers` | Verified | Deterministic connector responses |
| Two persistent failures reach dead-letter | `results.json`; `audit_after.jsonl` | Verified | No external queue is used |
| Duplicate delivery is skipped | `test_reliable_skips_duplicate_delivery` | Verified | In-memory idempotency reference pattern |
| Unapproved action is blocked | `test_reliable_blocks_unapproved_action` | Verified | Synthetic approval flag |
| No network calls are made | source inspection; `network_calls: 0` in results | Verified | Reference simulator only |
| This improved a client's production system | None | Prohibited | Do not claim |
| This guarantees production reliability | None | Prohibited | Do not claim |
| This is an imported and executed n8n workflow | None | Prohibited | Pattern maps to n8n; runtime import is not proven |
