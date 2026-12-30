# Evaluation of Brain PR 141

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 141](https://github.com/banking-lab/brain/pull/141), open when we checked it. Only the new computation of a rule's revision is judged here, not the payment rules.
- **Brain commits:** [`2d5c01f15df568c6f25b1f1db5effd0a0da1ef36`](https://github.com/banking-lab/brain/commit/2d5c01f15df568c6f25b1f1db5effd0a0da1ef36) (main) and [`e2f45569147fae5074fcf46c2993332d26b7336d`](https://github.com/banking-lab/brain/commit/e2f45569147fae5074fcf46c2993332d26b7336d). The next head, [`1b9c4b7ae0a935b4f8b8946959d1812281a73e39`](https://github.com/banking-lab/brain/commit/1b9c4b7ae0a935b4f8b8946959d1812281a73e39), leaves this computation unchanged and gives the same five revisions.

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

**Correct it first, then merge.** The aim is right: work on an unrelated check should not undo an approval. But a check of a rule in an approved set can now be weakened or deleted while the approval stays valid. The old computation noticed this.

## The question

Can a change to the checks, cases or sources of a rule go unnoticed while the approval of that rule stays valid?

| Kind of change | Main | PR 141 |
|---|---|---|
| Text of a case, or a row in the source registry | Noticed | Noticed |
| Public traces | Noticed, by the code | Noticed, by the code. They still count as a whole |
| A check in one of the set's own groups | Noticed | Noticed |
| **A check of a rule in the set that belongs to another group** | Noticed | **Not noticed** |
| A check that has nothing to do with the set | Moves the revision without need | Ignored, as intended |

A set is one rule with all its prerequisites. Its groups of checks come from `ROOTS` in `scripts/spec_checks.py`.

## What we tried

Each change was made alone in the verification model. Where needed we updated the recorded state in Reviewed-Scope, as a normal change would. We then compared the revisions of MSG-09, CLR-08, EXC-01, SCT-06 and SCT-21. The first six are not noticed with PR 141 and move all five with the old computation.

| Change | Sets that contain the rule |
|---|---|
| Weaken the Ordinary check `reject` (SCT-04) | SCT-21 |
| Delete the Ordinary check `sealed-payable` (SCT-03) | SCT-06, SCT-21 |
| Delete the Ordinary link `rejection` (SCT-04 and SCT-11) | SCT-21 |
| Weaken the Dispatch check `original-reference` (MSG-02) | All five |
| Weaken the Instant check `service-replay` (CLR-06) | CLR-08, SCT-06, SCT-21 |
| Delete the Expanded corridor link `hold` (ACC-02) | SCT-06, SCT-21 |
| Control: weaken a Messages check | Noticed by both |
| Control: weaken a Books check of a statement | Ignored by PR 141, as intended |

- **No warning.** For the six changes the delivery check printed only the three notices that were already due on the branch.
- **Brain's tests.** We ran them in full on four of the six. Three passed. Deleting the link `rejection` failed one test, because that test quotes the row as text.
- **A check that fails is still caught.** If a change makes a check fail, a test of the model fails. The gap concerns checks that are weakened, deleted or rewritten so that they pass.

## Why

The Ordinary group hangs on SCT-20 alone. SCT-20 is not a prerequisite of SCT-06 or SCT-21, and it now stands in Transfer-Recovery. So the two sets that hold the 28 rules for an ordinary payment count only the Messages and Issuer groups. The Ordinary group, which tests many of their rules, is left out. Before, this did not matter, because every revision covered the whole model.

`test_only_its_own_checks_move_a_revision` tries only MSG-09. It asserts that an Ordinary check does not move MSG-09, which is right. No test asks whether it moves SCT-21.

For the same reason the readiness report of SCT-21 names no failing Ordinary check once the recorded state is updated. This was so before the change too.

**R1, R2 and R6 have no group at all.** Checks of MSG-01 and MSG-02, which belong to their sets, never counted for them, before or after. That is an older limit and no reason to hold this pull request.

## Suggested correction

1. Add SCT-06 and SCT-21 to `ROOTS` with the group "O".
2. In `own_rows`, also keep a row that names a rule of the set, whichever group it belongs to.
3. In the test, add SCT-21 and CLR-08, each with a check of another group that must move it and one that must not.

We tried steps 1 and 2 in a copy. All six changes then moved every set that contains the rule, and the unrelated Books check was still ignored. We did not run Brain's full tests on that copy.

- **Cost:** SCT-06 and SCT-21 then also move with the Ordinary checks of SCT-19 and SCT-20, which are not in their sets. That is a needless renewal at times, not a hidden change.
- **Limit of step 2:** rows that name a path and no rule, such as a boundary fault, follow only through their group.
- **Timing:** the correction moves all five revisions once. Renew the review lines before the owner is asked, so that the owner does not have to approve twice.

The sentence in Harness-Improvement that a revision covers "its own checks only" is true only after this correction.

## Limits

- One evaluator chose the changes after reading the code. They show what can happen, not how often.
- The payment rules, their sources and the review of the 28 rules were not evaluated.
