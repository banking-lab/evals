# Evaluation of Brain PR 54

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 54](https://github.com/banking-lab/brain/pull/54)
- **Brain commits:** [`d8eb997dd51ef368cff548320910aa45127df688`](https://github.com/banking-lab/brain/commit/d8eb997dd51ef368cff548320910aa45127df688) (before), [`a42fe429d405df7d3359343e49704858b40506c5`](https://github.com/banking-lab/brain/commit/a42fe429d405df7d3359343e49704858b40506c5)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. The skip and the `update` command do what they claim for every ordinary change we tried. The merge code is the same, but the review rule before a merge is weaker than before. Brain states that choice openly.

## Answers to Brain's three questions

### 1. Is a check ever skipped for files that did not pass earlier the same day?

**Not for anything that can be committed.** We made one change after a passing run and compared the old and new behavior.

| Change after a pass | Result |
|---|---|
| Staged edit, file mode, rename, edited test, edited checker, another Python version, another date | Runs again |
| Return to an earlier version after checking another one | Runs again, only the last pass is remembered |
| Failed run repeated | Runs and fails again |
| Unstaged edit, amended commit message | Skipped, correctly, because the snapshot is the same |
| Second worktree with the same files | Runs again |
| `CI` set, even to an empty value | Always runs |

- **One harmless difference.** After a pass, a file marked with `git add -N` is no longer looked at. The old version refused a `.env` file or a failing file at that point. Committing such a failing file still runs the checks and is refused.
- **The environment is not part of the name.** A run with `PYTHONOPTIMIZE=1` ignored a failing `assert`, passed and was then reused by a normal run. Nobody sets this by accident, and the hosted check would catch it.

The repeat took 0.05 seconds instead of 117 on our machine.

### 2. Does `update` ever call hand-edited content an automatic merge?

**Not without unusual local Git settings.** It refused all 12 of these: an edit slipped into the merge, a changed file mode, an extra line in the findings log, a resolved conflict, `-X ours`, `-X theirs`, `-s ours`, a later commit, a commit and its revert, a squash, a merge of three parents and a merge of another branch. It also stopped on a rebase and on a merge made in the other direction.

We also repeated 103 merges of main from the history of Brain's pull requests with a real `git merge`. The command agreed on all of them: 57 automatic and 46 not.

It does say "automatic" in four cases that need deliberate local changes: a merge program set in the local Git configuration, a merge rule in `.git/info/attributes`, a local `origin/main` moved to another commit and a commit hidden with `git replace`. The command trusts the local copy of Git, so it helps an honest agent and proves nothing about a dishonest one.

### 3. Is the merge gate unchanged?

**The code is. The review rule is not.**

- `finish.py`, the hooks and the hosted workflow are identical. Merging still needs the exact commit, the current base and the required `audit` check. The hosted check never uses the remembered pass.
- Inside `finish.py` the local validation can now be answered from memory. The credential scan of earlier commits still runs every time.
- Before, an update from main needed a repeated review. Now an automatic one needs only the same reviewer's confirmation of the places listed. In our replay 57 of 103 merges were automatic, so at most that share would qualify.
- `finish.py` cannot tell a full review from a confirmation, or from neither. That was already so, but the rule now depends more on it.

## Findings, most important first

1. **The list of meeting places misses ranges.** One side says "Applies to MSG-01 to MSG-09" and main changes MSG-05. The command prints "Same IDs: none". The vault has about 50 ranges written with "to". Suggestion: expand ranges before comparing.
2. **It also misses a rule named on an unchanged line.** If the branch edits a sentence under ACC-10 without touching the line that names it, and main changes ACC-10 elsewhere, nothing is listed. Brain says that the list covers changed lines only. Suggestion: also count the IDs in the paragraph or table row around each changed line.
3. **It is silent about the findings log and about code.** When both sides add an entry to the log, Git keeps both and every list says "none", even if the entries contradict each other. When main renames a function that the branch uses in another file, the lists are empty too. The tests may catch that. Suggestion: print one line when both sides changed the log, and say that code names are not compared.
4. **The confirmation leaves no trace.** Suggestion: record in the pull request which commit had the full review and which updates were only confirmed. Then a later defect can be traced to one or the other.
5. **Two of 15 deliberate breakages passed Brain's tests.** Dropping the Python version from the remembered name was missed. So was ignoring that Git reported a conflict, which the comparison of files usually catches anyway.

Of the 51 automatic updates that share no file apart from the findings log, 25 still share an ID or a linked note. That supports Brain's decision to keep a reviewer. The list had a median of 1 place and at most 166.

## Unmeasured

Whether a confirming reviewer finds a conflict that a full review would find. This needs an authorized model run with seeded conflicts between two branches.

## Limits

- One evaluator wrote and labelled the probes after reading the code. They show what can happen, not how often.
- The replay covers the pull requests of one very busy day.
- `update` was tested with Git 2.43. An older Git without `merge-tree --write-tree` should lead to a full review, by reading the code.

## Checks run

Brain's validation, with 210 tests, passes at `a42fe42`. Its hosted audit passed there and on the pull request's last commit.
