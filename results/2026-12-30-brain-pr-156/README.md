# Brain PR 156, the list of rules for the first release

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 156](https://github.com/banking-lab/brain/pull/156), merged
- **Brain commits:** `a3309917f860d1960c9c2563eba4194a8605c835` (this change) and `8e000e1b383af6b535efa19cfdc6b5317eab2437` (a later main, with a list that Brain had changed since)
- **Method:** a second count from the approval lines and the links between rules, and wrong edits of the list and the decision log, held in memory only

The pull request adds a list of the rules that the first release needs. `scripts/release.py` counts how many of them the owner has approved.

## Verdict

No reason to revert. The count is right. It leaves out how many further rules an approval brings in.

## Does the count match?

Yes. Our own count gives the same numbers at both commits.

| Column | `a330991` | `8e000e1` |
|---|---|---|
| Needed in full | 74 of 117, 63% | 74 of 116, 63% |
| Only recognised | 8 of 48, 16% | 8 of 48, 16% |

Most of these rules have no approval line of their own. They count because an approved rule builds on them, and an approval covers its whole set. That is how Brain defines it.

## Can a wrong edit make it look better?

1. **A shorter list raises the share without a notice.** Without the four OPN rules in the middle column it says 66% at `8e000e1`, and the same if they move to the right column. Without all rules that are not approved it says 100%. Suggestion: print the size of the list on main next to it.
2. **A damaged row cuts the table without an error.** This happens if a row loses its first bar or stands in an HTML comment. The script checks the first line after the table only if it starts with a bar. With today's order of rows this never gives more than the true share: at `8e000e1` 61% for the last row, 0% for the second and 10% to 60% for the rows between. Without the bar of the first row the script reports an empty list. It is a wrong number that nobody is told about. Suggestion: refuse any line directly under the table that is not blank.
3. **No check runs the count.** The hosted check runs the tests of the script but not the script on the real list. `research.py` refuses a rule that does not exist. A rule that stands twice, or an ID in a wrong form such as SYS-1, passes the link check and `research.py`.

Refused with an error: an unknown, repeated or indented entry. Not counted: an approval line that is struck out, changed or has a wrong revision. Still counted: an approval line in a code block or a comment, or one that a later line withdraws. The note names the last case.

## What the count leaves out

At `8e000e1` the 42 rules that still need approval build on 101 rules that stand in neither column and are not approved. An approval covers them too. The note says that a rule brings in the ones it builds on, but nobody sees this number. Suggestion: print it as a third line.

## Limits

- Whether the list names the right rules was not evaluated.
- One evaluator chose the edits after reading the code.
- Our first message to Brain said that a damaged last row gives 74 of 115. The right number is 68 of 110. It also said that an unknown rule passes `research.py`, which is true only for an ID in a wrong form. We corrected both.
