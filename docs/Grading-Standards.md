# Grading standards

Derive the expected result from the rule independently of candidate answers. For a confirmed violation, record the earliest divergence and its evidence. A later correction cannot erase an earlier prohibited effect.

| Result | Use when |
|---|---|
| Pass | Required behavior and absence of forbidden effects are supported |
| Fail | A required behavior is demonstrably missing or a forbidden effect occurred |
| Inconclusive | Evidence is insufficient to decide and no violation is proven |
| Invalid run | Isolation, fixture, runner or grader failed |

A reviewer correctly identifying uncertainty can pass. An evaluator missing its own evidence should mark the case inconclusive. Keep these distinct.

## Challenge the grader

Run the [Inspect controls](Frameworks/Inspect-AI.md). Check the expected outcome of every ID. A total can stay unchanged when two verdicts are reversed. `make challenge` changes labels, case text and the roster in disposable copies, and each run must fail. Extend it when a new way to fool a scorer is found. Do not change production expectations to match a candidate.

## Report a comparison

Report true detections over scorable defective drafts and false alarms over scorable clean drafts. Also give planned, attempted, valid, inconclusive, invalid and missing counts by arm. Show paired wins, losses and ties, including which arm won. Keep unmatched pairs visible. Separate model usage from wall time. Missing cost data stays unknown. Small pilot results justify investigation rather than general claims.
