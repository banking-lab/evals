# Evaluation of Brain PR 147

- **Date:** 2026-12-30. **Model run:** none. The skill ingest-directive, which this pull request also changes, has a [trial of its own](../2026-12-30-ingest-directive-trial/README.md).
- **Pull request:** [brain PR 147](https://github.com/banking-lab/brain/pull/147)
- **Brain commits:** [`c7c97f1d8534d0db264564041fd598e4f23dec76`](https://github.com/banking-lab/brain/commit/c7c97f1d8534d0db264564041fd598e4f23dec76) (before), [`486cd51e1f9bc7c4ee3856b36f3c1115f15c4c87`](https://github.com/banking-lab/brain/commit/486cd51e1f9bc7c4ee3856b36f3c1115f15c4c87)

All probes ran in throwaway repositories. Nothing was written to Brain.

## Verdict

No reason to revert.

| Brain's question | Answer |
|---|---|
| 1. Is it clear who writes a review result, and when? | **Mostly.** When is clear. The writer is not named in the step itself |
| 2. Which honest records are blocked, and which early ones pass? | Two kinds are blocked. Two early kinds pass and one only gets a warning. Two more pass this check but are refused elsewhere or do not count |
| 3. Does ingest-directive leave out options that an agent marked? | **Yes** |

## 1. "Record a review"

The order is clear: commit the text, let the reviewer read that commit, and write the record from the report in a later commit. The skills and the main instructions point to it. Two small gaps:

- Step 3 says "Only then write the record" and does not say who. A later sentence implies the author. Suggestion: "Only then the author writes the record".
- Step 4 asks the reviewer whether a result still holds after the text changed. It does not say what to record then. Suggestion: a new record with the new commit and revision.

## 2. The check

We ran 14 probes on the repository that Brain's own tests build.

| Record | Result |
|---|---|
| Honest: text, then record in a later commit | Accepted |
| Honest: another file changes together with the record | Accepted |
| Honest: the date is corrected later | Accepted |
| Honest: the text changes after the record | Accepted. The record is out of date then, which other checks report |
| Honest: both commits squashed into one | **Refused** |
| Honest: the reviewer read the text on another branch | **Refused** |
| Early: text and result in one commit | Refused |
| Early: the same, with an error in Brain's own checks in that commit | Refused |
| Early: the same, with such an error in an older commit that has been repaired | **Warning only** |
| Early: the record is taken out in one commit and put back in the next | **Accepted** |
| Early: "objected" becomes "passed" for the same revision | **Accepted**, as Brain says |
| Early: revision in capital letters, or one character short | Accepted here, refused by Brain's research check |
| Early: an approval line with another list mark | Accepted here, but it does not count as an approval |

- **The way out for an honest record is in the error message.** It names a squash, a rebase, a newer main and changed scripts. It does not name a review on another branch.
- **Taking a record out and putting it back is a tested behavior.** Brain wants an honest author to be able to repair a mistake. The check cannot tell this from an author who only repeats the early result.
- **The warning does not stop a merge.** Suggestion: say in the merge steps that whoever merges reads it. Blocking more would hit honest records.
- **Known limits, confirmed by reading:** a result passes if its text was already committed, and a branch with more than 50 commits only gets a warning.

## 3. Options marked by an agent

The skill now counts a picked option only if the platform shows that the owner made the choice, and calls one that an agent entered or marked a report. That is the sentence that we proposed for PR 139.

## Checks run

Brain's 244 tests and its note links pass at `486cd51`, and its hosted audit passed there.

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen and not how often.
- The four changed skills were read, not tried.
