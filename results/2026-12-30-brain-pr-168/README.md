# Brain PR 168, approvals that a change undoes

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 168](https://github.com/banking-lab/brain/pull/168), merged
- **Brain commit:** `9f0c9d1cb95acbc0ce5fff2e81aa4dd96d30b867`
- **Method:** made-up changes in throwaway clones, each checked with Brain's delivery check, and a replay of the last 90 changes on main

An approval of the owner names a revision of the approved text. If a change alters that text, the approval no longer counts. The delivery check used to warn about this. Now it refuses the change, unless the decision log marks the approval as withdrawn with a date and a reason, or holds a new review and a new approval.

## Verdict

No reason to revert. The check stops the ordinary ways to undo an approval, and it would have refused none of the last 90 changes.

| Brain's question | Answer |
|---|---|
| 1. Can a change still undo an approval on main and pass? | **Yes**, in a few ways. See points 1 to 4 |
| 2. Is honest work refused? | **Rarely.** See points 5 and 6 |

## Refused, as claimed

- a sentence added to the note of an approved rule or to an example note
- a remark in the row of a source, or a new link to that source in a research note
- an approval line or a review line that is dropped, or withdrawn without a date
- another way to compute the revision in the scripts
- a withdrawal of only one of several approvals that the change undoes
- an edit on an old branch, merged with a main that had just renewed the approval

If a row of a rule or the whole log is removed, the check stops with another error.

## Still passes

1. **A gap that names an approved rule.** An approved set also stops counting when an open gap names one of its rules. With R1 added to the row of G017, 11 sets count instead of 19, and the first release shows 37 approved rules instead of 90. The revision does not change, so the check only prints a notice, which says that the lines are not undone. Finding such a gap can be honest work, and the approvals count again once it is closed. But the owner should see it. A row that names `*` for all rules leaves none of the 19 sets, also with only a notice. Suggestion: name the sets that stop counting.
2. **An old approval can come back.** After a renewal, a change can put the old text back. If the old lines were not marked as withdrawn, the old approval counts again, although the owner has approved a newer text. The new instructions ask for these marks. On main, CLR-08, EXC-01 and MSG-09 each have two older pairs of lines without one. A merge that keeps only the older side and a change that takes the mark off have the same effect. Suggestion: mark the six pairs, and refuse a change that removes a mark.
3. **Any reason and any date will do.** The reason can be "x" or the word REASON from the template, and the date 2099-01-01.
4. **The check can be removed.** The hosted check runs the scripts of the pull request. If a change switches this check off and edits a rule, the check itself passes. The unit tests then fail and stop the change, so it would also have to alter those tests. Then only the review could notice it. We did not try that last step.

## Honest work

The new check lets these pass: an unrelated note, the roadmap, a comment in a script, a full renewal, a withdrawal of all affected approvals, and merges of a newer main that had renewed or withdrawn approvals.

In the replay each change was judged with the scripts of its own time. Two of the 90 changes moved approved texts. Both renewed the approvals, so they pass.

5. **A renewal is refused until the owner has answered.** The new text alone is refused, and so is the text with its review. Brain's script for delivery runs the check before it pushes, so it does not push the text that the reviewer and the owner need to see. From reading the hooks, a plain push still works, and then the hosted check fails. Suggestion: describe that way, or refuse only at the merge.
6. **Spacing counts.** A second space inside a line or an added blank line in an approved note is refused. The message names the note, so this is a nuisance and no danger.

The 38 tests of the script and the hosted check pass.

## Limits

- One evaluator chose the changes after reading the code. They show what can happen and not how often.
- The replay used the changes as they were merged. The steps before each merge were not replayed. Only two of them moved approved texts, and before 38 of them only two approvals counted. So the replay shows few false alarms and says little about real conflicts.
- Brain names two limits itself: the check cannot see whether the owner knows of a withdrawal, and some sets are not protected while main has an error.
