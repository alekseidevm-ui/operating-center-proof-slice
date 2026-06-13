# Walkthrough

1. Open the dashboard.
2. Review the top summary: pending review, completed dry-run actions, and blocked actions.
3. Select the first action item.
4. Approve it and observe the audit panel.
5. Reject the second action and enter a correction.
6. Confirm that memory updates with the correction.
7. Download or inspect the audit log.
8. Run `python3 scripts/simulate_agent.py` to reproduce the same control pattern from the command line.

Key point: the agent prepares and organizes work, but anything external-facing remains draft-only until an operator approves it.

