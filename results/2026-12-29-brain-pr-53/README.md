# Evaluation of Brain PR 53

- **Date:** 2026-12-29. **Model run:** none. This is a review of the change and a proposed trial, not a result about its effect.
- **Pull request:** [brain PR 53](https://github.com/banking-lab/brain/pull/53)
- **Brain commits:** [`9f9d2edcef40d02cad66b7683c5a5f5b21783131`](https://github.com/banking-lab/brain/commit/9f9d2edcef40d02cad66b7683c5a5f5b21783131) (before), [`779fc5673a4f57064b612a1c46ecfd62728b9b6e`](https://github.com/banking-lab/brain/commit/779fc5673a4f57064b612a1c46ecfd62728b9b6e)

## Verdict

A reasonable provisional step, with no reason to remove it. Its effect is unknown. Brain asked whether the step finds event-order defects that a careful reading misses, how many of its reported gaps are false, and what it costs in reading and time. None of this can be answered without a trial.

## What the change does

It adds one paragraph to the review-specification skill, which grows from 621 to 771 words, and one record to the findings log. No code changes.

## What Brain's own test supports

| Claim | Our reading |
|---|---|
| Careful readers missed a real defect | **Supported in part.** At `5a246ec` the note says how to pay a creditor but not that the payment lowers the restricted amount. We confirmed this in the text. That six readers missed it is Brain's report. |
| Readers with a program find it | **Both did, but the cause is open.** They also got a list that named a payment to the creditor. |
| Running every order finds defects | **Not shown by this test.** Both defects appeared after two events, while the rules were being written as steps. Brain relies on earlier models in its Lifecycle-Audit note for this. |

Of the three known defects, the program readers found one that the others had missed, one that five of six had already found, and missed the third. False gaps were not counted. Brain states these limits itself.

## Findings on the wording, most important first

1. **It does not ask for the numbers that would settle its value.** The findings log says to count false gaps, but the skill does not. Suggestion: ask the reviewer to report how many gaps the program raised and how many the check by hand rejected.
2. **The program repeats the reader's own misreading.** The same person reads the rule, writes the step and checks the result. A sum that adds up cannot show a rule that was read wrongly or left out. Suggestion: let someone else check the event list and the steps against the text before the results are used.
3. **Two express rules that conflict can stay hidden.** The program finds "two answers" only if the author wrote both rules into the same step. Brain's eighth challenge, recorded later in [brain PR 57](https://github.com/banking-lab/brain/pull/57), found such a conflict between closing an account and an attachment. Suggestion: for each event, first list every rule that applies in that state, then write the step.
4. **Deleting the program removes the evidence.** A second reviewer cannot tell a sound run from a wrong one. The skill already asks for a list of what was left out. Suggestion: also keep the event list, the rule named for each step and the count of orders run in the review record. The program can still go.
5. **"Up to about six" is unclear.** It may mean six events or six orders. Six events give up to 720 orders.

## Proposed trial

**We propose 16 runs with one model.** 12 is the least that could support a claim about defects found beyond single drafts. The other 4 use sound drafts, without which false gaps on clean text stay unknown. No run is authorized.

| Part | Plan |
|---|---|
| Drafts | 8 new invented rule sets: 6 with two seeded event-order defects and one other defect each, 2 sound ones. None uses Brain's notes or its known defects |
| Arms | Brain at `9f9d2ed` and at `779fc56`, which differ only in this paragraph and its log record |
| Runs | 8 drafts × 2 arms × 1 repeat × 1 model = 16 |
| Task | The same words in both arms: review the draft and report each defect with an example that shows it. The task must not mention orders of events, a list or a program |
| Tools | Both arms can run Python. Otherwise the trial would test the tool, not the step |
| Event-order defects | An event with no stated effect, two express rules that conflict, a sum that depends on order, a second event of the same kind |
| Other defects | For example a wrong limit or a missing actor, to see whether the step draws attention away from them |

Different drafts matter more than repeats, because repeats of one draft are not independent evidence.

**Measures**

- **Main measure, event-order defects found:** out of 12 per arm, compared draft by draft.
- **Other defects found:** out of 6 per arm, reported separately.
- **False gaps:** reported gaps where the text gives one clear result, per draft and separately for the two sound drafts. Two graders judge each gap without knowing the arm. A true gap that we did not seed counts separately.
- **Cost:** time, tokens and commands per run.
- **Use of the step:** whether the agent opened the skill, listed events and ran a program. Without this, no difference could mean that nobody followed the step.

**What it could show**

- If the new version finds more defects in all 6 defective drafts, chance alone is an unlikely reason (two-sided sign test, p = 0.03). One tie or loss already makes the result a signal only.
- Even a step that truly helps on 9 of 10 drafts would win all 6 only about half the time, and less often if the old version already finds both defects in a draft. So a mixed result would not show that the step is useless.
- A large rise in false gaps or cost would be visible.

**What it could not show**

- Whether the step helps with defects it does not describe. The event-order defects match its wording, so the trial favors it.
- **Whether the list or the program helps.** This needs a third arm with only the sentence about listing events: 8 more runs, 24 in total. We recommend it, because Brain's own test left exactly this open and a list should cost less than a program. The main comparison stays the two Brain versions, and the third arm is secondary.
- Whether other models behave the same. Each further model adds 16 runs, or 24 with the third arm.
- Whether it finds rare defects in real Brain notes, which are longer and refer to each other.
- Small differences in either direction.

**Before a first run** it needs the owner's approval for the model and usage, 8 protected drafts with a separately checked key, a grader for reported gaps (the [pilot grader](../../docs/Pilot-Grading.md) grades improved checks, not gap reports) and rules fixed in advance. One rehearsal per arm on a public practice draft would give the cost estimate and show whether the drafts are hard enough. We have none now, because writing and running a program may take much longer than the pilot's tasks.

## Limits

- One evaluator read the change. The findings on wording are judgments, not measurements.
- We did not see the outputs of Brain's eight readers, only its record of them.

## Checks run

Brain's validation, with 200 tests, passes at `779fc56`. Its hosted audit passed there and on the pull request's last commit.
