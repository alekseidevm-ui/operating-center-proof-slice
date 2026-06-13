# Architecture

```text
Synthetic transcript
  -> intake parser
  -> workspace router
  -> action planner
  -> approval policy
  -> dry-run executor
  -> audit log
  -> memory update
  -> dashboard review
```

## Components

### Intake Parser

Reads a transcript or task note and extracts action items. The proof slice uses deterministic parsing so the demo is replayable.

### Workspace Router

Maps each action to a workspace and project using keyword rules. This models the private operating-center need to keep unrelated work separated.

### Approval Policy

Each action gets a risk level:

- `low`: may be prepared automatically.
- `review`: may be drafted but needs operator review.
- `blocked`: cannot execute until the operator changes scope.

### Dry-Run Executor

The executor never sends external messages and never changes remote systems. It creates a draft record and writes the decision to the audit log.

### Memory Store

Operator corrections are stored as JSON preferences. The next planning pass can use those preferences to avoid repeated mistakes.

