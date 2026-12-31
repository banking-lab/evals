# Brain PR 269, the fixes for our findings on approvals

- **Date:** 2026-12-31. **Model run:** none.
- **Pull request:** [brain PR 269](https://github.com/banking-lab/brain/pull/269), not merged when we tested it
- **Brain commit:** `92535e08861d88ee0d9047a0c58dbb1e54478612`, compared with [our findings](../2026-12-31-brain-approvals/README.md) at `a7d187a09de539e05ca3ae069caaddd373f5af24`
- **Method:** 28 tries of the first evaluation (all of `rechecks.py`, four of `hidden_lines.py` and seven of `ends.py`) and its 12 made-up decisions again, 13 new tries, 7 more made-up decisions, and a replay of 42 merges with the new scripts

## Verdict

The fixes close what we reported, apart from one case. An approval that nobody gave is still not mentioned if its rules do not count yet for another reason. We found nothing that speaks against the merge.

| Finding | Now |
|---|---|
| 1. No task and no look ahead before 28 January | Fixed. The task `first-source-rechecks` counts the 16 sources, names S520 and gives the command that lists them. It is blocked until 20 January. From 14 January the daily run names all sources due within 14 days and the 32 sets that rest on them |
| 2. A recorded change taken back in silence | Fixed. The old finding, also with its words in another order, is refused. A new reason is shown to the reviewer with the sets that count again |
| 3. Empty source checks pass in silence | Fixed. They still pass, but each is listed with its reader, passages, finding and sets |
| 4. Two slips in the table of checks | Fixed. An edit of the revision that would end a block is refused. A wrong revision in a new "unchanged" record is named |
| 5. The delivery check does not mention a new approval | **Mostly fixed.** See point 1 below |
| 6. A formula block is not refused | Fixed |
| 7. Decisions in other words reopen no check | Fixed for the four examples we gave. See point 3 below. Three wordings that we had not reported still pass: a try "against a real bank", an "attempt against a live service" and "tests" |

A withdrawn approval with the reason "a b c" is now refused too.

## New findings

1. **An approval is not mentioned while its set does not count.** We added a question with a made-up passed reading, then a review and an approval of ACC-28 that the owner never gave. Today the check names the set. On 28 January, with sources overdue, the same change passes without a single line. So it does if an open question names the rule. When the set starts to count later, the message says that its approval "was recorded before" and asks to check that the overdue source or the open question is gone. It does not send the reviewer to the owner's words. The label `approval` on the pull request, which Brain sets once, stays the only sign. Brain's findings log says that the delivery check names an approval that comes with a later push. In this case it does not. Suggestion: name every new approval line when it is recorded, whether or not its set counts.
2. **A changed source shortens the notice for the others.** We recorded S317 as changed on 20 January. From then to 27 January the run names 2 sources and 3 sets. The other sources of January are due just the same, but the sets that rest on them do not count, so they are left out. They are named as soon as S317 is settled, or on the day they are due. So up to 14 days of notice are lost while the change is open. In January the task in the queue covers this. Suggestion: name the due sources of every set with a valid approval line, also if something else stops it.
3. **Ordinary uses of "run" now reopen checks.** "The owner starts the daily run of the bank at 08:00" and "The bank limits the evening run to local payments" make the checks of G002 stale. Of seven such sentences five did. This is the careful side, and none of the 52 entries in the present log is caught by the new words alone. It may matter once the log speaks of the payment runs of the banks.

## Honest work

- An honest reason for taking a change back, a corrected revision in a "changed" record, and a full renewal of 29 sets after a changed source all pass.
- The replay judged each of the 42 merges since `9f0c9d1` with the new scripts. In the five merges that recorded approvals, the number of sets named equals the number of new approval lines: 1, 9, 22, 6 and 1. In the other 37 none is named. Twelve merges were stopped, all by the check that asks for a text to be committed before its review. This comes from our replay, because a merge on main joins both in one commit.
- **Many lines at once.** 17 source checks on 28 January itself give 49 lines, because each set that counts again is named too. If they are recorded before the sources are due, only the 17 lines about the checks appear.

If a change switches the new message off in its own scripts, the documented command that runs main's own check still shows it.

## Limits

- The pull request conflicts with main and had no hosted check at this commit when we looked. The merged version has to be looked at again.
- One evaluator chose the tries after reading the code. They show what can happen and not how often.
- The clock was moved for Brain's scripts only. No source was opened.
- Of Brain's unit tests we ran `test_approvals.py` and `test_careful.py`. Both pass.
- A newer check on main, which refuses an answer without a finished question, also stops a careless false approval. It is not part of this pull request and was not evaluated. Our tries satisfied it with a made-up question.

## Repeat it

As in the [first evaluation](../2026-12-31-brain-approvals/README.md#repeat-it), with the commit in `BRAIN_COMMIT`. The clones need that commit, for example with `git fetch origin pull/269/head`.

```sh
WORK=/path/to/folder BRAIN_COMMIT=92535e08861d88ee0d9047a0c58dbb1e54478612 python3 -B results/2026-12-31-brain-pr-269/tries/run.py results/2026-12-31-brain-pr-269/tries/fixes.py
```

`ordinary.py` and the scripts of the first evaluation run the same way with this [run.py](tries/run.py). `replay.sh CLONE SCRIPTS COMMIT ...` judges past merges with other scripts. SCRIPTS is the absolute path of a `scripts` folder, for example from `git archive COMMIT scripts`.
