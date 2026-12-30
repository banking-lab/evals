# Brain PR 158 as merged, tasks shown as GitHub issues

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 158](https://github.com/banking-lab/brain/pull/158), merged
- **Brain commit:** `fee7fd6b1c91bf8df82d56bed50cc5699d5c0b73`. The [earlier report](../2026-12-30-brain-pr-158/README.md) covers two versions before the merge
- **Method:** the function that plans the changes, against a made-up GitHub. The real issues, labels and milestones were only read, as they stood on the evening of 30 December

## Verdict

No reason to revert. The issues show what is open. They do not yet show what is done or what waits for the owner.

| Brain's question | Answer |
|---|---|
| 1. Are the earlier findings fixed, and is there a new way to touch an issue of somebody else? | **Fixed, apart from rare cases.** See below |
| 2. Is a copy from two close runs closed by the next run, and the right one kept? | **Yes**, with one exception after a change by hand |
| 3. Can a reader tell what is done, what is open and what waits for the owner? | **Only what is open** |

## 1. The earlier findings

| Finding | Now |
|---|---|
| 1. Closes or overwrites an issue that a member wrote | Fixed, apart from case A below |
| 2. A task that quotes a mark makes duplicates | Fixed. The check refuses such a text |
| 3. Two changes by hand make a duplicate | Stays, and Brain says so |
| 4. A label with other capitals never settles | Fixed |
| 5. Trusts any origin | Fixed, by reading. The queue comes from the official repository |
| Where the owner answers | Fixed. An issue with the label "needs your decision" would say it |

A quote in a member's issue is now safe if it is marked as a quote, stands in a code block or has text after it. An issue of a stranger without the label is safe.

Two rare cases remain:

- **A. The closing sentence pasted at the end.** A member writes an issue without the label and ends it with the script's own closing sentence and mark. The script closes it as a duplicate. If the task has no issue yet, the script takes this one over and replaces its title and text.
- **B. The label added by hand.** An issue with the label "work queue" and the exact title of a task counts as the script's own. Usually the script's issue is older, and then this one is closed with its text unchanged. If this one is older, or the task has no issue yet, its text is replaced, and a newer issue of the script is closed. This way of matching repairs an issue whose text somebody replaced. Suggestion: an issue with the mark wins over one that only has the title.

## 2. Two runs at the same time

We simulated 20,000 pairs of runs with random timing and a list that lags behind by up to four changes. Sometimes the two runs saw different queues. In 2,887 pairs a copy was left after both runs. One more run, with a list that was up to date, closed it each time and kept the issue with the lowest number. The share says nothing about real use, because the timing was made hard on purpose.

If somebody closes the older copy by hand and goes on in the newer one, the script turns this around. It opens the older one and closes the newer one. The comments stay where they were written.

## 3. What a reader sees

| Question | From issues and milestones alone |
|---|---|
| What is open? | **Clear.** The 24 issues match the 24 unfinished tasks. A run without changes reports no difference |
| What can start now? | **Partly.** Eight tasks that are not marked as blocked wait for other open tasks. Only the text of the issue says so |
| What is done? | **Not visible.** No issue is closed, so all three bars show 0. Brain's own count says that 74 of the 116 rules that the release needs in full are approved. The milestone says that its bar does not count rules, but gives no number |
| What waits for the owner? | **Not visible.** No issue has the label "needs your decision". Brain's list of [choices for the owner](https://github.com/banking-lab/brain/blob/fee7fd6b1c91bf8df82d56bed50cc5699d5c0b73/07-Decisions/Owner-Choices.md) has 101 numbered open questions. [Issue 174](https://github.com/banking-lab/brain/issues/174) waits for the owner's agreement and is only marked as blocked |

Suggestions: one issue with the label that links to the list of choices, the label on issue 174, and the number of approved rules in the text of the first milestone.

One small point: a task that is finished and taken out of the queue in the same merge is closed as "not planned". If it is first marked as done, it is closed as "completed".

The 20 tests of the script and the 15 tests of `finish.py` pass here.

## Limits

- The made-up GitHub copies only what the script uses. The loop around the plan was rebuilt for the simulation, so the calls to GitHub themselves were not tested.
- One evaluator wrote the probes after reading the code. They show what can happen and not how often.
- What a reader understands was judged by one evaluator, not by asking the owner.
