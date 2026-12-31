# Brain PR 269 as merged

- **Date:** 2026-12-31. **Model run:** none.
- **Pull request:** [brain PR 269](https://github.com/banking-lab/brain/pull/269), merged
- **Brain commit:** `bf3efe7f972e33a99b4db16e9ee262482f19b863`, compared with our [check before the merge](../2026-12-31-brain-pr-269/README.md) at `92535e08861d88ee0d9047a0c58dbb1e54478612`
- **Method:** the change between the two commits read in full for the scripts, all tries of the check before the merge again, and two new tries

## Verdict

The case that was left is closed, and so are the two smaller points, one of them in part. No new problem found.

| Point from before the merge | Now |
|---|---|
| 1. An approval that nobody gave is not mentioned while its set does not count | **Fixed.** It is named when it is recorded, with what still holds it back, and the reviewer is asked to look for the owner's words. If the set starts to count later, the message asks for the owner's answer again |
| 2. A changed source shortens the notice for the others | **Fixed.** With S317 recorded as changed on 20 January, the run names 32 sets instead of 3, and the other sources that are due |
| 3. Ordinary uses of "run" reopen checks | **Partly.** Three of seven ordinary sentences still reopen the checks of G002, before it was five. The owner's own words that we had reported still do, as they should |

Brain's findings log said that the delivery check names an approval that comes with a later push. That is true now.

## New tries

- **An approval without a review line** passes, but it is named, with the missing review as the reason.
- **An approval of a text that is taken back in the same change** passes, but a message says that it does not cover the present text and that the revision should be checked. When the text comes back later, the set is named, and the reviewer is asked whether the log holds the owner's answer. So this way is not silent either. In our try that second change was also refused, because the same edit undid approvals of other sets.

## The other tries

The 28 repeated tries of the first evaluation and the 13 tries from before the merge pass or are refused as they were then. Of the 12 made-up decisions, the same 8 reopen a check and the same 4 stay silent. The clock moved to 28 January still gives 6 of 131 approved rules if nobody opens the sources, and 131 with the 16 due that day recorded.

## Limits

- One evaluator chose the tries after reading the code.
- The words "start" and "limit" before "run" no longer count. "The owner limits every run" therefore reopens nothing. Brain's method says that such an entry must name the gap or the plan.
- The replay of past merges and Brain's unit tests were not run again.
- No source was opened. Nothing protects the approvals on 28 January except the task in Brain's queue and the daily message.

## Repeat it

As in the [check before the merge](../2026-12-31-brain-pr-269/README.md#repeat-it), with this commit in `BRAIN_COMMIT`. The new tries are in [more.py](tries/more.py):

```sh
WORK=/path/to/folder BRAIN_COMMIT=bf3efe7f972e33a99b4db16e9ee262482f19b863 python3 -B results/2026-12-31-brain-pr-269/tries/run.py results/2026-12-31-brain-pr-269-merged/tries/more.py s_no_review s_later_text
```
