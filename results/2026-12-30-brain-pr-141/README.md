# Evaluation of Brain PR 141

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 141](https://github.com/banking-lab/brain/pull/141), open when we checked it. Only the new computation of a rule's revision is judged here, not the payment rules.
- **Brain commits:** [`2d5c01f15df568c6f25b1f1db5effd0a0da1ef36`](https://github.com/banking-lab/brain/commit/2d5c01f15df568c6f25b1f1db5effd0a0da1ef36) (main) and [`e2f45569147fae5074fcf46c2993332d26b7336d`](https://github.com/banking-lab/brain/commit/e2f45569147fae5074fcf46c2993332d26b7336d). The next head, [`1b9c4b7ae0a935b4f8b8946959d1812281a73e39`](https://github.com/banking-lab/brain/commit/1b9c4b7ae0a935b4f8b8946959d1812281a73e39), leaves this computation unchanged and gives the same five revisions.
- **Corrected version:** [`60afce68a1bab33806b3acff319b55adfa82aa45`](https://github.com/banking-lab/brain/commit/60afce68a1bab33806b3acff319b55adfa82aa45), see [the recheck](#recheck-of-the-correction)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

**At `e2f4556`: correct it first. At `60afce6`: corrected, and we see no objection left to this computation.** The aim is right: work on an unrelated check should not undo an approval. But in the first version a check of a rule in a reviewed set could be weakened or deleted while the review, and later the approval, stayed valid. The old computation noticed this. Brain corrected it within half an hour of our message.

Sections up to "Suggested correction" describe `e2f4556`. At that commit no owner approval of the five sets counted yet, because three waited for a renewal and two for a first answer. So the gap concerned the review lines, and the approvals once given.

## The question

Can a change to the checks, cases or sources of a rule go unnoticed while the approval of that rule stays valid?

| Kind of change | Main | PR 141 |
|---|---|---|
| Text of a case, or a row in the source registry | Noticed | Noticed |
| Public traces | Noticed, by the code | Noticed, by the code. They still count as a whole |
| A check in one of the set's own groups | Noticed | Noticed |
| **A check of a rule in the set that belongs to another group** | Noticed | **Not noticed** |
| **A check of another rule whose example also names a rule of the set** | Noticed | **Not noticed** |
| A check of another group that has nothing to do with the set | Moves the revision without need | Mostly ignored, as intended. Some rows without a group still count |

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
- **Brain's tests.** With five of the six changes all 231 tests pass. Deleting the link `rejection` fails one, because that test quotes the row as text.
- **The second kind** was found by the independent review of this report. For example, `repair-advice` checks COR-04, and its example also names MSG-08. Deleting it went unnoticed for all five sets.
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

We tried steps 1 and 2 in a copy. All six changes then moved every set that contains the rule, the unrelated Books check was still ignored, and Brain's 231 tests passed. **It was not complete:** the second kind of change stayed unnoticed. Brain's own correction covers it.

- **Cost:** a set then moves with every Ordinary check, also of rules outside it. For SCT-06 these are SCT-04, SCT-07, SCT-11, SCT-19 and SCT-20, and for SCT-21 they are SCT-12, SCT-19 and SCT-20.
- **Timing:** the correction moves all five revisions once. The review lines should be renewed before the owner is asked, so that the owner does not have to approve twice.

## Recheck of the correction

Brain solved it in another way: a row of another group counts if it names a rule of the set, itself or through its example. We checked `60afce6`.

- **All six changes move every set that contains the rule.** Both controls behave as before, and so do the case and the source.
- **Every row in turn.** We deleted and changed each of the 405 lines of the verification model that hold text, for each of the five sets. No row that concerns a rule of the set goes unnoticed. Between 108 and 141 lines are ignored, depending on the set.
- **Brain's new test does the same** and finds the examples in another way than the code. That is a good test.
- **Rest:** about 40 rows that concern only other rules still move a set, mostly rows that carry no group. This is on the safe side.
- **The five new review lines** name the current revisions.
- **For MSG-09, CLR-08 and EXC-01** the part of the revision that covers rules, cases and sources is the same as on main at `f171c13`. Only the computation moved them, as Brain says.

A new commit in the pull request can move a revision again, so compare them once more before the owner is asked.

## Limits

- One evaluator chose the changes after reading the code. They show what can happen, not how often.
- The first version of this report missed the second kind of change.
- The payment rules, their sources and the review of the 28 rules were not evaluated.
