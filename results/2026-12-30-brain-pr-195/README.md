# Brain PR 195, the corrected product manager skill

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 195](https://github.com/banking-lab/brain/pull/195), merged
- **Brain commit:** `e386864cbd03d405804dfad4c5fb693566ece6ef`
- **Method:** reading the skill `manage-product` against Brain's other instructions and the milestones on GitHub, and running the check that the skill names on throwaway copies

The pull request answers our five points on [PR 162](../2026-12-30-brain-pr-162/README.md).

## Verdict

No reason to revert. Whether agents follow the skill is still not measured.

| Point on PR 162 | Now |
|---|---|
| 1. Unclear when a review may edit | Resolved. A review changes nothing unless the owner asks for changes |
| 2. The end of "First release 1" looked forbidden | Resolved. Approval of a named list can end a stage, not the release |
| 3. A correction can withdraw an approval | Resolved for step 5 |
| 4. Milestone names stand in three places | Mostly resolved. See A below |
| 5. Questions may be asked again each time | Mostly resolved. See C below |

## Would an agent keep approvals from moving?

For the corrections of step 5, yes by reading. The command that the skill names gives the right warnings:

| Staged change | Result |
|---|---|
| A sentence added to the note Payment-Entry | Warnings for nine approved sets of rules, after five seconds, and one of lower priority for three more |
| A sentence changed in the roadmap | No warning about an approval |
| The same on a branch behind main | No warning about an approval |

All three runs also ended with an error that asks for a new record of findings. That is normal before the record is written, but step 5 does not say so. An agent could take the error for a fault in its correction. Suggestion: say in step 5 that this error can wait.

The other steps edit notes too, and only step 5 names the check. Brain's delivery script runs it later. Its warning says to undo the change or to ask the owner again, but it does not stop the delivery. Our first message to Brain said that this instruction is missing. We corrected it. Suggestion: say it once, before step 1, for every edit.

Choices about scope and policy stay with the owner. The text is clear on this.

## New problems

- **A. The milestone on GitHub says more than main.** The skill says to change GitHub only to match main. The first milestone there now says "Approved so far: 80 of the 132 rules". The number is right today, but the roadmap has no such line, and the script for issues does not write it. A strict agent would remove it, and nobody is told to update it. Suggestion: let the script write the number, or say in the roadmap who updates it.
- **B. A milestone that seems finished has no clear mode.** The description names this case. The text on edits names only questions, reviews, planning and work after a decision. Suggestion: treat it as a review.
- **C. The date of a question has no fixed place.** The skill asks to note when a question was asked. The tables of [choices for the owner](https://github.com/banking-lab/brain/blob/e386864cbd03d405804dfad4c5fb693566ece6ef/07-Decisions/Owner-Choices.md) have no column for it, and no open question has a date. A run without edits may ask but cannot note the date, so the next one may ask again. Suggestion: add a column, and let the answer name the questions whose date is still to be noted.

The rule that planning may edit, and the rule to take back only the agent's own lines, cause no new problem by reading.

## Limits

- One evaluator read the skill, after suggesting parts of its text.
- The proposed trial has not been approved, and none has started. If it is approved, this commit or a later corrected one should be tested.
