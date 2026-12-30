# Brain PR 158, tasks shown as GitHub issues

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 158](https://github.com/banking-lab/brain/pull/158), not merged when we tested it
- **Brain commits:** `77e579be49a41913abc8a7ebf71e822566b1f304` (first version) and `971c823fb36437b2988ca3685abc48d5308012bb` (second version). Later commits were not checked.
- **Method:** the real script against a made-up GitHub in a throwaway repository. No real issue was read, made or changed by the probes.

The list of tasks in Brain stays the only source. After each merge a new script, `scripts/issues.py`, makes one issue per unfinished task and corrects or closes the others.

## Verdict

No reason not to merge the second version. Findings 1 and 2 are small and best fixed first.

| Brain's question | Answer for the second version |
|---|---|
| 1. Can it touch an issue it did not create, duplicate or lose a task, or publish unmerged work? | **Yes, in rare cases.** See findings 1 to 5. We found no lost task |
| 2. Would an agent that reads Harness-Improvement change the task and not the issue? | **Yes, by reading.** One gap about where the owner answers |
| 3. Does it weaken a check, or leave a merge half finished when GitHub fails? | **No** |

## Findings

Each can be repeated with a queue and one or two made-up issues.

1. **It can close or overwrite an issue that a member wrote.** The script recognizes its issues by a hidden mark. Take a member's bug report without the label, with the text `a body with <!-- queue task: one --> is matched`. The script closes it as not planned. If the task `one` has no issue yet, it replaces the title and the text instead. The first version needed the label for this. An issue of a stranger is safe unless somebody adds the label. Suggestion: accept the mark only directly after the sentence that the script writes, and still allow a footer after it. Our first message to Brain said “only as the last line”, which would break the footer that a cloud session adds. We corrected it.
2. **A task whose text quotes a mark makes duplicates.** With the task `one` and the text `Say what <!-- queue task: two --> means`, plus a task `two`, three runs made 13 issues and closed 11 of them. Every run ended with an error. The first version made four issues in three runs. The condition for reopening a blocked task has the same fault. The same suggestion helps, or a check that refuses a mark in either text.
3. **Two changes by hand make a duplicate.** This happens if somebody removes the label and replaces the text, or replaces the title and the text. One such change alone is repaired.
4. **A label with other capitals never settles.** If the label exists as "Work queue", every run gives up after four rounds.
5. **Run by hand, it trusts any origin.** In a clone whose origin is a fork it publishes the queue of the fork. `finish.py` checks the origin, `issues.py` does not. A local commit or an unsaved change is never published.

**Where the owner answers.** The label "needs your decision" invites the owner to answer on the issue. The note says that comments are never an approval, while the skill ingest-directive accepts the owner's own message. Suggestion: say in the issue where to answer.

## What changed between the versions

| Case | First version | Second version |
|---|---|---|
| Label removed by hand | Duplicate | Repaired |
| Mark removed by hand | Duplicate | Repaired |
| Title with a space around it | Changed at every run | Refused |
| Milestone missing on GitHub | Stops halfway, and again at each run | Stops before the first change |
| List shifts while it is read | Could close the real issue | Counted once, by reading |

## A failure of GitHub

If GitHub refuses after two of four issues, the next run makes the other two and no duplicate. If the update fails after a merge, `finish.py` says that the merge stands, prints a warning and ends normally. All 260 tests, the handoff check and the hosted audit pass on the second version.

## Limits

- The made-up GitHub copies only the parts of the real one that the script uses. Its limits on speed and its delays were not reproduced.
- One evaluator wrote the probes after reading the code. They show what can happen and not how often.
- No agent was run, so the answer to question 2 rests on reading.
