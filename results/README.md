# Results

Each test has one folder here, named by date and test. The [evaluation log](../docs/Evaluation-Log.md) summarizes all of them. Everything needed to read or grade it again is in plain form.

| Date | Test | Cases |
|---|---|---|
| 2026-12-29 | [First pilot, 24 trials](2026-12-29-first-pilot/README.md) | Used |
| 2026-12-29 | [Brain PR 33](2026-12-29-brain-pr-33/README.md) | None |
| 2026-12-29 | [Brain PRs 29 and 30](2026-12-29-brain-pr-29-30/README.md) | None |
| 2026-12-29 | [Brain PR 24](2026-12-29-brain-pr-24/README.md) | None |
| 2026-12-29 | [Brain PR 21](2026-12-29-brain-pr-21/README.md) | None |
| 2026-12-29 | [Brain PR 15, follow-up](2026-12-29-brain-pr-15-follow-up/README.md) | None |
| 2026-12-29 | [Brain PR 15](2026-12-29-brain-pr-15/README.md) | None |

## What a folder holds

A test without a model run needs only its report, as `README.md`, with the date and full Brain commits. A test with a model run holds:

- the date, exact model IDs and full Brain commits
- the rules and roster fixed before the first trial, and the task text
- the cases, answers and hidden siblings
- every trial's output and grades, including failed and discarded trials
- the limits of the result

## Rules

- Publish cases only after every trial that uses them has been graded. Until then, publish only their fingerprint.
- Never score an agent on a published case as if it were new. Published cases show regressions only.
- Give each set of hidden cases its own marker, so that a published marker never appears in a hidden set.
- Leave out raw session logs, credentials and personal details.
- Do not edit a published result. Correct the text in its README and say what changed.
