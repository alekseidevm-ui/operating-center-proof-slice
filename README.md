# Operating Center Proof Slice

Public-safe proof package for an approval-gated operating-center agent.

This repository is a clean extraction from private automation and operating-center work. Private data, customer-specific context, credentials, internal URLs, commercial documents, formal reference numbers, and identifying details were removed or replaced with synthetic fixtures.

## What This Demonstrates

- Transcript/task intake.
- Workspace and project routing.
- Action plan generation.
- Human approval before any external-facing action.
- Safe draft/action simulation.
- Human-readable audit log.
- Memory update from operator correction.
- Failure handling for rejected or unsafe actions.

The demo is intentionally small. It is designed to be walked through in a few minutes and to show control patterns rather than a large private system.

## Run The Dashboard

No package install is required.

```bash
python3 -m http.server 8787
```

Open:

```text
http://localhost:8787/app/
```

## Run The Agent Simulation

```bash
python3 scripts/simulate_agent.py
```

The script reads a synthetic transcript from `data/sample_transcripts/`, routes action items, applies the approval policy, writes `data/audit.jsonl`, and updates `data/memory/operator_preferences.json`.

## Reproduce The Workflow Reliability Case

```bash
python3 scripts/reliability_case.py
python3 -m unittest discover -s tests -v
python3 visuals/generate_reliability_card.py
```

The reliability case reproduces a silent false success: a connector returns HTTP `200`, but no
committed CRM record exists. It compares status-code-only handling with receipt validation, bounded
retry, dead-letter, idempotency, approval and audit controls. All six fixtures are synthetic. See
`docs/reliability_case.md` and `proof/reliability/` for replayable evidence.

## Repository Layout

```text
app/
  index.html
  styles.css
  app.js
data/
  sample_transcripts/
  memory/
  audit.jsonl
docs/
  architecture.md
  walkthrough.md
scripts/
  simulate_agent.py
  reliability_case.py
  scan_public_safety.py
tests/
  test_reliability_case.py
proof/reliability/
  results.json
  audit_before.jsonl
  audit_after.jsonl
  summary.md
portfolio/
  upwork_reliability_item.md
  reliability_loom_script.md
SANITIZATION.md
```

## Provenance

This is not a production deployment and does not include private integrations. It is a public-safe proof slice derived from real operating-center patterns:

- task intake;
- routing;
- approval gates;
- local-worker safety policy;
- audit trails;
- memory and correction handling.

All fixtures are synthetic.

## Safety Boundary

The demo never sends messages, calls external APIs, accesses private files, deploys code, or changes remote systems. External actions are represented as drafts or dry-run records.
