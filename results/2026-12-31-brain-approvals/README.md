# Brain PRs 196, 201, 220, 223 and 231, how approvals end and last

- **Date:** 2026-12-31. **Model run:** none.
- **Pull requests:** [196](https://github.com/banking-lab/brain/pull/196), [201](https://github.com/banking-lab/brain/pull/201), [220](https://github.com/banking-lab/brain/pull/220), [223](https://github.com/banking-lab/brain/pull/223) and [231](https://github.com/banking-lab/brain/pull/231), all merged
- **Brain commit:** `a7d187a09de539e05ca3ae069caaddd373f5af24`, compared with our report on [PR 168](../2026-12-30-brain-pr-168/README.md) at `9f0c9d1cb95acbc0ce5fff2e81aa4dd96d30b867`
- **Method:** 43 made-up changes in throwaway clones, each judged by Brain's delivery check, a replay of the 20 merges since `9f0c9d1`, 12 made-up decisions for PR 231, and Brain's checks with the clock moved. The scripts of the tries are [here](tries/run.py).

PRs 220 and 223 matter most for approvals. PR 196 matters for lines that readers do not see. PR 201 changes an instruction. PR 231 concerns the checks of open questions and does not touch approvals.

## Verdict

No reason to revert. The gaps we reported on PR 168 are closed or answered. The new record of source checks works, but no open task asks anybody to fill it, and one edit of it brings approvals back without a word.

| Question | Answer |
|---|---|
| Can an approval be lost in silence? | **Not by a change that we tried.** By the calendar, **almost**: a report shows it and no check fails. See point 1 |
| Can one be kept or brought back in silence? | **Yes**, through the new table. See points 2 to 4 |
| Can one be faked in silence? | **Not quite.** If somebody writes the lines, the delivery check passes without a message. A label on the pull request is the only sign. See point 5 |
| Is honest work refused? | **Not in our tries**, apart from a change of spacing. No approval check stopped any of the 20 merges |
| Does a changed source still end approvals? | **Yes**, on the day it is recorded, also with a wrongly copied revision |

## The drop on 28 January 2027

It still happens unless somebody acts, and it is now larger, because more rules are approved.

| Day | Approved rules of the first release |
|---|---|
| 27 January | 131 of 131 |
| 28 January, no source checked again | 6 of 131 |
| 28 February, no source checked again | 0 of 131 |
| 28 January, the 16 due sources recorded as unchanged on 27 January | 131 of 131 |
| 29 January, the same | 114 of 131 |
| 29 January to 25 February, the source due on 29 January (S520) recorded too | 131 of 131 |
| 26 February, the same | 6 of 131 |

The approved sets rest on 110 sources. 16 are due on 28 January, one on 29 January, six on 27 February and 85 from 28 to 30 March. The other two are due in June. The 16 are S064, S204, S225, S226, S230, S253, S315 to S319, S332, S335, S340, S356 and S371. They have a review interval of 30 days, so they come back every month.

## Findings

1. **No open task before the drop.** Brain knows of it: the decision log says that the owner was told, and Brain's findings log names a look ahead with `--as-of` as a countermeasure. But the task `source-date-refresh` is done, because the method exists. The table has no record yet, and no open task asks anybody to read the 17 sources of January. No scheduled run looks ahead. On 28 January the research report counts 110 sources that need review instead of 7, and 3 sets that pass instead of 35. No check fails, and the delivery check says nothing about an unrelated change. Suggestion: add a task due before 28 January, and run the existing `--as-of` 14 days ahead in the daily workflow, with the names of the sources and the approved sets that rest on them.
2. **A recorded change can be taken back in silence.** With S317 recorded as changed on main, 7 of 131 rules count. A pull request that turns the result into "withdrawn" and leaves the finding as it was passes without a message, and 131 count again. The note asks for a reason, but nothing checks it. Suggestion: ask for a reason, as for a withdrawn approval, and show it to the reviewer.
3. **An empty record of a check passes in silence.** Sixteen rows with "x" as reader, passages and finding keep all 131 rules. The note says that a script cannot see whether somebody read the source, and that the reviewer opens at least three. But the delivery check does not tell the reviewer that there are new records. Suggestion: list them, with the sets that they keep valid.
4. **Two smaller slips in the table.** If a source is recorded as changed on the very day of its row, a later edit of the revision in that record ends the block, without a message. The note names the wrong revision as a limit, but not the later edit. An "unchanged" record with a wrong revision has no effect. The note says so and points to the research report, which lists it. The delivery check is silent, so an author who does not read that report may believe that the source is done until the approvals stop.
5. **The delivery check does not mention a new approval.** We added a review and an approval of ACC-28, which the owner never approved, under the sentence "Nothing was decided". The check passes without a word. No script can know what the owner said, and Brain names that limit. Brain's script does give such a pull request the label `approval`. The label does not say which sets start to count, and it is set only while the pull request has no kind, so an approval in a later push can miss it. The check now names each set that stops counting and not one that starts. Suggestion: name those as well, so that the reviewer looks for the owner's words. This would also show point 2.
6. **A formula block is not refused.** Lines between two `$$` count, while code blocks, comments, HTML tags and Obsidian comments are refused. We did not check how GitHub or Obsidian shows such a block. Suggestion: refuse `$$` too.
7. **Decisions in other words do not reopen a check (PR 231).** "The owner stops every run until further notice", "allows a dry run", "permits a proof of concept" and "settled gap 2" leave the checks of G002 current. Before, every entry reopened them. The method says that such an entry must name the gap or the plan, but nothing reminds the author. This does not affect approvals.

## What we reported on PR 168

| Point | Now |
|---|---|
| 1. A gap that names an approved rule | Fixed. Each set that stops counting has its own warning. It still passes, which is right for honest work |
| 2. An old approval comes back | Fixed. Refused with the old text alone and with the old text and lines |
| 3. Any reason and date | Mostly fixed. "x" and the year 2099 are refused, "a b c" passes |
| 4. The check can be switched off | Answered. It still can, but the documented command runs main's own check, and it refused our try |
| 5. A renewal cannot be pushed | Fixed. It is pushed with a warning and refused before the merge |
| 6. Spacing counts | Unchanged |

PR 196 also closes two points on [PR 159](../2026-12-30-brain-pr-159-merged/README.md): lines in a code block or comment are an error, and a withdrawn pick needs a reason, which the reviewer sees. By reading, PR 201 closes the points on [PR 195](../2026-12-30-brain-pr-195/README.md) about the approval check, a finished milestone and the date of a question.

## A source that changed

- A change recorded with the right or a wrong revision stops the approvals at once and names the sets.
- Taking the row out, changing its day, calling it unchanged or deleting the table is refused. A later look that finds nothing new does not lift the block.
- A new date in the row of the source alone is refused. A new date with new reviews, new approvals and marks on the old lines passes, and all 131 rules count again.
- An "unavailable" result does not extend anything.

## Honest work

In the replay each merge was judged with its own scripts against the commit before it. The approval check stopped none of the 20. Seven were stopped by another check, which asks that a text was committed before its review. This comes from our replay: a merge on main joins the text and its review in one commit.

Brain's 14 files of unit tests pass with the clock on 28 January, so the lapse does not block work. This was run apart from the tries, with the command below.

## Limits

- One evaluator chose the tries after reading the code. They show what can happen and not how often.
- The clock was moved for Brain's scripts only. No source was opened, so we do not know whether any of the 16 has changed.
- Two merges at the same time were not tried. The changes to the list of the first release in PR 196 were not tried either.
- Whether agents follow the new instructions was not measured.

## Repeat it

The scripts need four clones of Brain, named `clone0` to `clone3`, in one folder. Each clone needs a Git name and email. The scripts reset these clones, so use none that you need.

```sh
WORK=/path/to/folder python3 -B results/2026-12-31-brain-approvals/tries/run.py results/2026-12-31-brain-approvals/tries/rechecks.py
```

`ends.py`, `hidden_lines.py` and `decisions.py` run the same way. `asof.py CLONE DAY ...` counts the approved rules on a day, and `replay.sh CLONE COMMIT ...` judges past merges.

For the unit tests on another day, run this in a clone of Brain. It takes several minutes.

```sh
EVAL_TODAY=2027-01-28 PYTHONPATH=/path/to/evals/results/2026-12-31-brain-approvals/tries/clock python3 -B -m unittest discover -s scripts -p "test_*.py"
```
