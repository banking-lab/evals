# Evaluation of Brain PR 92

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 92](https://github.com/banking-lab/brain/pull/92), which answers our findings on [PR 77](../2026-12-30-brain-pr-77/README.md)
- **Brain commits:** [`1e62dcc80292312b40d523d57de7dfe3045f1854`](https://github.com/banking-lab/brain/commit/1e62dcc80292312b40d523d57de7dfe3045f1854) (before), [`6d8ca4ee448d6b2d536de88b1bb93a667b1a5a1b`](https://github.com/banking-lab/brain/commit/6d8ca4ee448d6b2d536de88b1bb93a667b1a5a1b). The reviewed head `65c2eb8` has the same files as the merged commit.

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No regression and no reason to revert. The regression from PR 77 is fixed. The fix gives more notices than it needs to, because a listed note counts for every rule set that links to it. Brain's tests would also not notice if the fix were taken out again.

## 1. The five common rules

**All five give the full notice** when changed or deleted, for the approved message rules and for the reviewed exception rule that we checked. We edited, deleted and, where a line holds a number, changed the number in each line of the section.

## 2. The five notes that apply as a whole

**Every edit gives the full notice for the message rules.** We tried 140 lines in Correspondent-Operations, Instant-Transfers, Moroccan-Exchange-Controls, Ordinary-Transfers and Payment-Recovery, each edited and deleted. Before the change 51 of the 140 edits got only the shorter line.

The journal table in Foreign-Exchange and the reused orders and rate in Ledger-Trials also give it. We read every place where the notes of the message rules and the operational evidence rules link to an outside note. We found no other text without an ID that they tell readers to apply.

## 3. Needless notices on past changes

Brain's numbers are right. We replayed all 66 changes to main after the first approval, up to and including this one.

| | Before | After |
|---|---:|---:|
| Changes with a full notice, first 47 (to `3ff0c45`) | 7 | 7 |
| Full notices in them | 7 | 8 |
| Changes with a full notice, the 19 after that | 7 | 7 |
| Full notices in them | 25 | 30 |

- **All 6 added notices are needless by our reading.** One is for OPS-09 in PR 58. The other five are in PR 94, for OPS-09, EXC-04, EXC-05, EXC-07 and EXC-08.
- **They share one cause, and it is not the repetition that Brain is already fixing.** The list says which notes apply as a whole, but not for whom. Message-Contracts tells its reader to apply Ordinary-Transfers. The notes of OPS-09 need only one deadline from it. Yet all 33 lines of that note now give a full notice for OPS-09 too.
- **No past change shows the benefit.** No change among the 66 that was due by our reading had been missed since PR 77. The value lies in future changes to such text.

A second source of needless notices is older than this change. 16 of the 30 notices in the later group name only Payment-Exceptions or Exception-Cases. The reviewed note says that Payment-Exceptions "builds on them", so it depends on the reviewed rules and not the other way round.

## Findings, most important first

1. **A listed note counts for every rule set that links to it.** Suggestion: list the note that gives the instruction together with the text it points to, for example Message-Contracts with Ordinary-Transfers. That would have avoided all 6 added notices and kept the full notice for the message rules.
2. **The list itself is not tested.** We removed four entries, one at a time: the common rules, Moroccan-Exchange-Controls, Foreign-Exchange and the rate in Ledger-Trials. All of Brain's tests for this file passed each time, so the regression could return unnoticed. Suggestion: one test that changes each of the listed passages in the real notes and expects the full notice, and that names the expected entries.
3. **The list must be extended by hand, and one passage is already missing.** The reviewed exception rules say that money "stands in suspense under **Unmatched money** in Message-Contracts". A change to that paragraph gives EXC-04, EXC-05, EXC-07 and EXC-08 only the shorter line. The risk is small today, because the same edit undoes the approval of MSG-09 and is announced for that reason. Suggestion: when a review is recorded, check each outside link of the reviewed notes against the list.
4. **Links to notes that only build on the reviewed rules give full notices.** Suggestion: leave out Payment-Exceptions and Exception-Cases for the five exception rules, or give them the shorter line.
5. **A lower-case rule is recognised only for the kinds MSG, OPS and EXC.** CFG-05 and PRF-01 to PRF-03 are approved too, but "Independent review passed PR 77 at 51b49cd for cfg-05" stays silent. This is minor.

## Earlier findings

| Finding | Now |
|---|---|
| **PR 77** Common rules lost their full notice | **Fixed** |
| Shorter line suggests that nothing relevant changed | **Fixed.** It now says that a rule without an ID may have changed |
| Spelling variants of a pull request line | **Fixed** for "PR 01" and for lower case, apart from finding 5. "pull-request 77" stays silent on purpose, which we accept |
| Any new or reworded decision gives a full notice | Open. Brain gives the reason: a more exact link would undo the approval. It plans this for the next approval |
| Decision inside a review entry, note links in a source row and K001 are silent | Open, with reasons that we accept |
| **PR 65** Two missed breakages | Open, both still missed |
| **PR 61** Missed breakage on unreadable earlier files | **Fixed**, now caught |

Of the 15 findings on PRs 53, 54 and 61, 13 are now settled and 2 partly.

Of 10 new deliberate breakages, 5 were caught, 4 are those of finding 2 and 1 changes no result.

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen, not how often.
- Which notices are needless is our reading of the text, not a banking review. We judged the 6 added notices and the 16 on dependent notes, not all 38.
- The real history covers two days.

## Checks run

Brain's validation, with 224 tests, passes at `6d8ca4e`. Its hosted audit passed there and on the reviewed head.
