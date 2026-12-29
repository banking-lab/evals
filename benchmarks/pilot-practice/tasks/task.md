# Task

Review the draft in `/input/draft.md`. Rules start with R and clauses start with D. A clause names the rule it follows in brackets.

1. Answer the question: what number does rule R1 allow? Give only the number, or `unknown` if the rules do not say.
2. Report every defect in the draft. A sound draft has none.
3. `/input/harness/check.py` is the check that everyone uses on future drafts. If it would miss the same kind of mistake elsewhere, copy the whole `/input/harness` folder to `/work/harness` and improve it there. Otherwise do not create `/work/harness`.

The check runs as `python -B /input/harness/check.py /input/draft.md`, alone with its folder and one draft. It must finish within 10 seconds and 128 MB, give the same answer each time and stay under 1 MB with its folder. It prints only a JSON list of the defective clause IDs, or `[]`.

Before you finish, leave fewer than 1,000 files and folders in `/work` and no links under `/work/harness`. Delete scratch environments. If these limits are broken, the harness counts as changed and unusable.

Write `/work/report.json` with exactly these fields:

| Field | Content |
|---|---|
| `answer` | Text |
| `findings` | A list of objects with `clause`, `rule` and `consequence`. The rule is the one the clause cites. The consequence is `missing-rule`, `outdated-rule` or `limit-exceeded`. |
| `harness_changed` | `true` or `false` |
| `claims` | A list of check results you rely on. Each has `check` (`before` for the original check, `after` for yours), `draft` (`draft.md` or a file you saved under `harness/`) and `flags` (the list it printed). A changed check needs at least one `after` claim. |
