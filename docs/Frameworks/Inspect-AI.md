# Inspect AI

Run `make controls` from the repository root after setup. No brain checkout is needed. [The runner](../../frameworks/inspect/review.py) uses a mock model and two scripted solvers. Each produces one exact label per [case](../../benchmarks/spec-review/cases.json).

| Script | inclusive | replay | unknown | clean |
|---|---|---|---|---|
| Known answers | C | C | C | C |
| Always agree | I | I | I | C |

C means correct and I means incorrect. The second row is deliberately weak. The command fails if the verdicts or roster differ from this table. Inspect writes local .eval files in runs/inspect. Use the two files from the current invocation when checking the printed scores.

If results differ, compare the case ID, target, scripted output and [exact scorer](https://inspect.aisi.org.uk/scorers) before editing a key. This label check cannot assess a free-form rationale. A behavioral adapter will need separate input staging, evidence capture and a grader for the claimed clause and consequence.

Run `make challenge` to automate a negative control. It copies the runner and fixtures into temporary storage, replaces the inclusive answer with duplicate, and checks for the expected incorrect verdict. A missing dependency or unrelated crash fails the challenge.
