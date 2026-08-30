from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from reliability_case import (  # noqa: E402
    calculate_metrics,
    load_scenarios,
    run_case,
    run_naive,
    run_reliable,
)


class ReliabilityCaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scenarios = load_scenarios()

    def test_naive_marks_missing_receipt_as_success(self) -> None:
        outcomes, _ = run_naive(self.scenarios)
        item = next(x for x in outcomes if x.scenario_id == "silent-failure-persists")
        self.assertEqual(item.status, "completed")
        self.assertIsNone(item.record_id)

    def test_reliable_requires_a_business_receipt(self) -> None:
        outcomes, _ = run_reliable(self.scenarios)
        item = next(x for x in outcomes if x.scenario_id == "silent-failure-persists")
        self.assertEqual(item.status, "dead_letter")

    def test_reliable_retries_and_recovers(self) -> None:
        outcomes, _ = run_reliable(self.scenarios)
        item = next(x for x in outcomes if x.scenario_id == "silent-failure-recovers")
        self.assertEqual(item.status, "completed")
        self.assertEqual(item.attempts, 2)
        self.assertEqual(item.record_id, "crm-002")

    def test_reliable_dead_letters_http_errors(self) -> None:
        outcomes, _ = run_reliable(self.scenarios)
        item = next(x for x in outcomes if x.scenario_id == "http-error")
        self.assertEqual(item.status, "dead_letter")
        self.assertEqual(item.attempts, 2)

    def test_reliable_blocks_unapproved_action(self) -> None:
        outcomes, _ = run_reliable(self.scenarios)
        item = next(x for x in outcomes if x.scenario_id == "approval-missing")
        self.assertEqual(item.status, "blocked")
        self.assertEqual(item.attempts, 0)

    def test_reliable_skips_duplicate_delivery(self) -> None:
        outcomes, _ = run_reliable(self.scenarios)
        item = next(x for x in outcomes if x.scenario_id == "duplicate-delivery")
        self.assertEqual(item.status, "duplicate_skipped")
        self.assertEqual(item.attempts, 0)

    def test_end_to_end_metrics_and_artifacts(self) -> None:
        naive, _ = run_naive(self.scenarios)
        reliable, _ = run_reliable(self.scenarios)
        metrics = calculate_metrics(self.scenarios, naive, reliable)
        self.assertEqual(metrics["scenarios"], 6)
        self.assertEqual(metrics["naive_false_successes"], 2)
        self.assertEqual(metrics["naive_duplicate_executions"], 1)
        self.assertEqual(metrics["naive_approval_bypasses"], 1)
        self.assertEqual(metrics["reliable_false_successes"], 0)
        with tempfile.TemporaryDirectory() as tmp:
            result = run_case(Path(tmp))
            self.assertEqual(result["network_calls"], 0)
            self.assertTrue((Path(tmp) / "results.json").exists())
            self.assertTrue((Path(tmp) / "audit_after.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
