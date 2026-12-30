# Inspect AI

We use it for the controls below. A [comparison](../../results/2026-12-30-open-source-runners/README.md) suggested it for the containers of our trial runner too. We [built and tested that](../../results/2026-12-30-inspect-runner/README.md). It fails three hostile checks that ours passes, saves little code and is slower, so our own runner stays.

Run `make controls` from the repository root after setup. No brain checkout is needed. [The runner](../../frameworks/inspect/review.py) uses a mock model and two scripted solvers. Each produces one exact label per [case](../../benchmarks/spec-review/cases.json).

| Script | inclusive | replay | unknown | clean |
|---|---|---|---|---|
| Known answers | C | C | C | C |
| Always agree | I | I | I | C |

C means correct and I means incorrect. The second row is deliberately weak. The command fails if the verdicts or roster differ from this table. Inspect writes local .eval files in runs/inspect. Use the two files from the current invocation when checking the printed scores.

If results differ, compare the case ID, target, scripted output and [exact scorer](https://inspect.aisi.org.uk/scorers) before editing a key. This label check cannot assess a free-form rationale. A behavioral adapter will need separate input staging, evidence capture and a grader for the claimed clause and consequence.

Each scripted answer holds only for the exact rule and draft it was written for. Editing either one fails the known-answer row even when the key is unchanged. To change a case, update the fixture and the runner's copy separately.

Run `make challenge` to automate the negative controls. In temporary copies it tries a wrong key, swapped keys, an unknown label, a changed rule, a corrected draft, a missing case, a duplicate case and an empty fixture. Each must fail for its expected reason and the unchanged copy must pass. A missing dependency or unrelated crash fails the challenge.
