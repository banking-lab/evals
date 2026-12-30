# Brain PR 159 as merged, careful results

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 159](https://github.com/banking-lab/brain/pull/159), merged
- **Brain commits:** `8e000e1b383af6b535efa19cfdc6b5317eab2437` (before) and `0c3ccb57b86000bfd7b89d5be15a978acd541827`. The [earlier report](../2026-12-30-brain-pr-159/README.md) covers a version before the merge
- **Method:** 53 made-up cases on the fixture of Brain's own public test, and a comparison of the old and new scripts on all rules

Where finished research finds no clear legal answer, the owner may pick a careful result for the lab. The check `--design` then lets the rule move on to design. The release check, `--ready`, stays blocked.

## Verdict

No reason to revert. No result has been picked yet, so both gaps below can be closed before the first pick.

| Brain's question | Answer |
|---|---|
| 1. Can a rule still move on without a recorded pick, with unfinished research, or where the law is clear? | **Not in our cases**, apart from gap A |
| 2. Does any text or count present such a rule as legally confirmed or ready to build? | **None found.** Gap B needs a mistaken closing first |
| 3. Does the note lead an agent to refuse an unsuitable case? | **Yes, by reading.** One entry elsewhere works against it |

## The earlier findings

| Finding | Now |
|---|---|
| 1. A conditional policy or scheme question does not block | Fixed |
| 2. The pick can come before the text | Mostly fixed. The entry must quote the result word for word. See gap A |
| 3. The author of a result can challenge it | Fixed, also for "The Peer" and "Peer 2" beside "Peer" |
| 4. A rule can say something else than its result | Now a task for the reviewer. `--design` still passes, as the note says |
| A gap closed by mistake, with its row and mark removed | Fixed. The pick that is left is an error |

A conditional question on behavior, operations or money still does not block. The note now says so and gives a reason.

## Two gaps

- **A. A pick in a code block or a comment counts.** The entry only has to quote the result somewhere. An entry that says "Nobody picked yet. Proposal: “Pay at once”", with the pick line in a code block, lets the rule pass `--design`. Suggestion: ignore code blocks and comments when reading picks.
- **B. A withdrawn pick needs no reason.** The new error message says to start the line with "- Withdrawn" and to name the law or ruling. The script does not check the second part. If the gap, the row and the mark are gone and the line only says "- Withdrawn: Owner picked …", `--ready` passes after a new review and approval of the rule. No warning at delivery names the pick. If the line is deleted or damaged instead, a warning appears. Suggestion: warn at each withdrawn pick, so that the reviewer reads the reason.

Brain names a third case itself: an entry that quotes the result as refused still passes.

## Where the mark shows

`--ready`, `--design`, `--status` and `--review` all show it, also for a rule that builds on the marked one. `release.py` shows it only with `--rules`. The two summary lines never count such a rule as approved.

## Reading the note

The conditions are complete and clear enough to refuse an unsuitable case. But question 52 in Brain's list of choices for the owner already offers one careful result for gap G015, while the search for G015 is recorded as incomplete. The note asks to finish the research first. Suggestion: say at question 52 that a yes is no pick.

## Comparison with the version before

The old and the new scripts give the same readiness, revisions and missing cases for all 490 rules, on the notes of the merged version. All tests and the hosted check pass.

## Limits

- The cases use a small made-up vault. They show what can happen and not how often. Six of them are refused only because the made-up input was malformed.
- One evaluator wrote them after reading the code.
- A script cannot tell whether a search was good or a result is careful. Brain says so too.
- No agent was run.
