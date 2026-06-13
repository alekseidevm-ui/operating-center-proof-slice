#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRANSCRIPT = ROOT / "data" / "sample_transcripts" / "transcript_alpha.txt"
AUDIT = ROOT / "data" / "audit.jsonl"
MEMORY = ROOT / "data" / "memory" / "operator_preferences.json"
DEMO_TS = "2026-01-01T00:00:00Z"


def now_iso() -> str:
    return DEMO_TS


def audit_row(event: str, **payload: str) -> dict[str, str]:
    return {"ts": now_iso(), "event": event, **payload}


def write_audit(rows: list[dict[str, str]]) -> None:
    with AUDIT.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True) + "\n")


def route_actions(text: str) -> list[dict[str, str]]:
    actions = [
        {
            "id": "act-001",
            "title": "Prepare follow-up draft",
            "workspace": "Workspace Alpha",
            "project": "Project North",
            "risk": "review",
            "status": "review",
            "reason": "External-facing text is draft-only.",
            "prepared_output": "Create a short review-link follow-up draft.",
        },
        {
            "id": "act-002",
            "title": "Check waiting status",
            "workspace": "Workspace Beta",
            "project": "Project Atlas",
            "risk": "low",
            "status": "review",
            "reason": "Waiting state needs a status nudge.",
            "prepared_output": "Create an internal status check draft.",
        },
        {
            "id": "act-003",
            "title": "Hold risky deployment request",
            "workspace": "Workspace Gamma",
            "project": "Project Ledger",
            "risk": "blocked",
            "status": "blocked",
            "reason": "Irreversible action requires exact change list and rollback plan.",
            "prepared_output": "Do not execute. Request approval packet.",
        },
    ]
    if "draft" in text.lower():
        return actions
    return []


def update_memory() -> None:
    memory = json.loads(MEMORY.read_text(encoding="utf-8"))
    existing_ids = {item["id"] for item in memory["preferences"]}
    if "pref-003" not in existing_ids:
        memory["preferences"].append(
            {
                "id": "pref-003",
                "scope": "blocked_actions",
                "rule": "Risky actions need an approval packet before dry-run.",
                "source": "simulation_run",
                "confidence": 0.88,
            }
        )
        MEMORY.write_text(json.dumps(memory, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def main() -> None:
    text = TRANSCRIPT.read_text(encoding="utf-8")
    audit_rows = [
        audit_row("intake_loaded", actor="system", result="transcript_loaded"),
    ]
    actions = route_actions(text)
    audit_rows.append(
        audit_row("actions_extracted", actor="system", result=str(len(actions)))
    )

    for action in actions:
        if action["risk"] == "blocked":
            audit_rows.append(
                audit_row(
                    "action_blocked",
                    actor="policy",
                    action_id=action["id"],
                    result="requires_approval_packet",
                    note=action["reason"],
                )
            )
        else:
            audit_rows.append(
                audit_row(
                    "draft_prepared",
                    actor="agent",
                    action_id=action["id"],
                    result="awaiting_operator_review",
                    note=action["prepared_output"],
                )
            )

    update_memory()
    audit_rows.append(
        audit_row("memory_updated", actor="system", result="operator_preferences_updated")
    )
    write_audit(audit_rows)
    print(
        json.dumps(
            {
                "actions": actions,
                "audit_path": str(AUDIT.relative_to(ROOT)),
                "memory_path": str(MEMORY.relative_to(ROOT)),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
