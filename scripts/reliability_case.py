#!/usr/bin/env python3
"""Deterministic before/after proof for workflow reliability controls.

All scenarios are synthetic. No network calls or external systems are used.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FIXTURES = ROOT / "data" / "reliability_scenarios.json"
DEFAULT_OUTPUT = ROOT / "proof" / "reliability"
DEMO_TS = "2026-08-31T00:00:00Z"


@dataclass(frozen=True)
class Outcome:
    scenario_id: str
    status: str
    attempts: int
    record_id: str | None
    reason: str


def load_scenarios(path: Path = DEFAULT_FIXTURES) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))


def valid_business_receipt(response: dict[str, Any]) -> bool:
    return (
        200 <= int(response["status_code"]) < 300
        and response.get("committed") is True
        and bool(response.get("record_id"))
    )


def audit_row(seq: int, event: str, scenario_id: str, **payload: Any) -> dict[str, Any]:
    return {
        "seq": seq,
        "ts": DEMO_TS,
        "event": event,
        "scenario_id": scenario_id,
        **payload,
    }


def run_naive(scenarios: list[dict[str, Any]]) -> tuple[list[Outcome], list[dict[str, Any]]]:
    """Model the common bug: HTTP 2xx is treated as completed work."""
    outcomes: list[Outcome] = []
    audit: list[dict[str, Any]] = []
    seq = 0
    for scenario in scenarios:
        response = scenario["responses"][0]
        seq += 1
        audit.append(
            audit_row(
                seq,
                "connector_response",
                scenario["id"],
                status_code=response["status_code"],
                committed=response.get("committed"),
                record_id=response.get("record_id"),
            )
        )
        if 200 <= int(response["status_code"]) < 300:
            status = "completed"
            reason = "HTTP status accepted without validating the business receipt"
        else:
            status = "failed"
            reason = "HTTP error detected; no retry or dead-letter path"
        outcomes.append(
            Outcome(
                scenario_id=scenario["id"],
                status=status,
                attempts=1,
                record_id=response.get("record_id"),
                reason=reason,
            )
        )
        seq += 1
        audit.append(audit_row(seq, "workflow_finished", scenario["id"], status=status))
    return outcomes, audit


def run_reliable(
    scenarios: list[dict[str, Any]], max_attempts: int = 2
) -> tuple[list[Outcome], list[dict[str, Any]]]:
    """Apply approval, receipt validation, retry, idempotency and dead-letter controls."""
    outcomes: list[Outcome] = []
    audit: list[dict[str, Any]] = []
    completed_keys: set[str] = set()
    seq = 0

    for scenario in scenarios:
        scenario_id = scenario["id"]
        key = scenario["idempotency_key"]

        if not scenario["approved"]:
            seq += 1
            audit.append(audit_row(seq, "action_blocked", scenario_id, reason="approval_missing"))
            outcomes.append(Outcome(scenario_id, "blocked", 0, None, "Approval is required"))
            continue

        if key in completed_keys:
            seq += 1
            audit.append(audit_row(seq, "duplicate_skipped", scenario_id, idempotency_key=key))
            outcomes.append(
                Outcome(scenario_id, "duplicate_skipped", 0, None, "Idempotency key already completed")
            )
            continue

        responses = scenario["responses"][:max_attempts]
        completed: Outcome | None = None
        for attempt, response in enumerate(responses, start=1):
            seq += 1
            audit.append(
                audit_row(
                    seq,
                    "connector_response",
                    scenario_id,
                    attempt=attempt,
                    status_code=response["status_code"],
                    committed=response.get("committed"),
                    record_id=response.get("record_id"),
                )
            )
            if valid_business_receipt(response):
                completed_keys.add(key)
                seq += 1
                audit.append(
                    audit_row(
                        seq,
                        "business_result_verified",
                        scenario_id,
                        attempt=attempt,
                        record_id=response["record_id"],
                    )
                )
                completed = Outcome(
                    scenario_id,
                    "completed",
                    attempt,
                    response["record_id"],
                    "Business receipt validated",
                )
                break

            seq += 1
            audit.append(
                audit_row(
                    seq,
                    "result_validation_failed",
                    scenario_id,
                    attempt=attempt,
                    reason="missing committed record_id or non-2xx response",
                )
            )

        if completed:
            outcomes.append(completed)
            continue

        seq += 1
        audit.append(
            audit_row(
                seq,
                "dead_letter_created",
                scenario_id,
                attempts=len(responses),
                alert="operator_review_required",
            )
        )
        outcomes.append(
            Outcome(
                scenario_id,
                "dead_letter",
                len(responses),
                None,
                "No valid business receipt after retries",
            )
        )

    return outcomes, audit


def calculate_metrics(
    scenarios: list[dict[str, Any]], naive: list[Outcome], reliable: list[Outcome]
) -> dict[str, int]:
    by_id = {row["id"]: row for row in scenarios}
    return {
        "scenarios": len(scenarios),
        "naive_false_successes": sum(
            item.status == "completed"
            and item.scenario_id.startswith("silent-failure")
            and item.record_id is None
            for item in naive
        ),
        "naive_duplicate_executions": sum(
            item.status == "completed" and by_id[item.scenario_id]["expected"] == "duplicate_skipped"
            for item in naive
        ),
        "naive_approval_bypasses": sum(
            item.status == "completed" and by_id[item.scenario_id]["expected"] == "blocked"
            for item in naive
        ),
        "reliable_false_successes": sum(
            item.status == "completed" and not item.record_id for item in reliable
        ),
        "recovered_by_retry": sum(item.status == "completed" and item.attempts > 1 for item in reliable),
        "dead_lettered": sum(item.status == "dead_letter" for item in reliable),
        "duplicates_skipped": sum(item.status == "duplicate_skipped" for item in reliable),
        "unapproved_blocked": sum(item.status == "blocked" for item in reliable),
    }


def outcome_dict(item: Outcome) -> dict[str, Any]:
    return {
        "scenario_id": item.scenario_id,
        "status": item.status,
        "attempts": item.attempts,
        "record_id": item.record_id,
        "reason": item.reason,
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, sort_keys=True) + "\n")


def summary_markdown(metrics: dict[str, int]) -> str:
    return f"""# Reliability case results

All fixtures are synthetic. The run makes no network calls and changes no external system.

## Test matrix

- Scenarios: **{metrics['scenarios']}**
- Normal success
- HTTP 200 without a committed record, then recovery
- Persistent HTTP 200 without a committed record
- Repeated HTTP error
- Duplicate delivery
- Missing human approval

## Before: status-code-only workflow

- False successes: **{metrics['naive_false_successes']}**
- Duplicate executions: **{metrics['naive_duplicate_executions']}**
- Approval bypasses: **{metrics['naive_approval_bypasses']}**

## After: reliability controls

- False successes: **{metrics['reliable_false_successes']}**
- Recovered by retry: **{metrics['recovered_by_retry']}**
- Sent to dead-letter with an operator alert: **{metrics['dead_lettered']}**
- Duplicate deliveries skipped: **{metrics['duplicates_skipped']}**
- Unapproved actions blocked: **{metrics['unapproved_blocked']}**

## Controls added

1. Validate the business receipt, not only HTTP status.
2. Retry a bounded number of times.
3. Create a dead-letter record and operator alert after exhaustion.
4. Use an idempotency key to prevent duplicate execution.
5. Require approval before the connector is called.
6. Write an audit event for every decision.
"""


def run_case(output_dir: Path = DEFAULT_OUTPUT) -> dict[str, Any]:
    scenarios = load_scenarios()
    naive, naive_audit = run_naive(scenarios)
    reliable, reliable_audit = run_reliable(scenarios)
    metrics = calculate_metrics(scenarios, naive, reliable)
    result = {
        "fixture_type": "synthetic",
        "network_calls": 0,
        "metrics": metrics,
        "before": [outcome_dict(item) for item in naive],
        "after": [outcome_dict(item) for item in reliable],
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "results.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=True, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    write_jsonl(output_dir / "audit_before.jsonl", naive_audit)
    write_jsonl(output_dir / "audit_after.jsonl", reliable_audit)
    (output_dir / "summary.md").write_text(summary_markdown(metrics), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = run_case(args.output)
    print(json.dumps(result["metrics"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
