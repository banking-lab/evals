# Brain PR 159, careful results

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 159](https://github.com/banking-lab/brain/pull/159), not merged when we tested it. It builds on [brain PR 156](https://github.com/banking-lab/brain/pull/156)
- **Brain commits:** `28678e4a8975e8120552df8a235008bff32de312` (main before) and `52b5dc4d77df3ea2f29d1cf77803f06744d8f87a`
- **Method:** 28 made-up cases on the fixture of Brain's own public test, and a comparison of the old and the new scripts on all rules of main

Where finished research finds no clear legal answer, the owner may pick a careful result for the lab. The rule then carries the mark "Not legally confirmed". A new check, `--design`, lets it move on to design. The release check, `--ready`, stays blocked.

## Verdict

No reason not to merge. Findings 1 to 3 should be fixed before the first real pick. The note says that no open question meets the conditions yet.

| Brain's question | Answer |
|---|---|
| 1. Can `--design` pass although it should not? | **Not for the cases that Brain named, with one limit.** Clear law, unfinished research, a challenge of an older text and a missing or changed pick block. Whether the owner saw this exact text is not checked. Findings 1 to 4 |
| 2. Does `--ready` stay blocked, also after a mistaken closing? | **Yes, as long as the mark stays.** The error messages lead towards removing it |
| 3. Does an agent handle a finished and an unfinished question correctly? | **Clear by reading, apart from finding 2.** Not tested with an agent |
| 4. Is any check weaker than on main? | **None found** |

## Findings

1. **Another open question can stay open.** A further question of the kind policy or scheme with the state "conditional" does not block `--design`. The note says that every open question of the gap needs a result. A question with the state "investigate" does block, and so does a conditional question on law or regulation.
2. **The pick can come before the text.** Step 2 asks the owner, and step 3 writes the row whose revision is recorded. Nothing compares the row with what the owner saw. Suggestion: the words under "What the lab does" must stand in the log entry, which a script can check. The note should also say where the results that were not picked are kept, because the table refuses a second result for the same question and rule.
3. **The author of a result can challenge it.** The check compares each challenger with the author of the gap or of the legal position, not with "Prepared by". With the same name in both places `--design` passes.
4. **A rule can say something else than its result.** The result says "Pay at once" and the rule "Hold the payment ten days". After a review and an approval of the rule, `--design` passes. Suggestion: tell the reviewer to compare the two.

Two minor points:

- A pick line inside a code block, under the words "nobody picked yet", counts as a pick.
- The age of the legal challenge is not checked. With that challenge dated 2020, `--design` passes. It still covers the present text.

## A gap closed by mistake

| What was removed | Result of `--ready` |
|---|---|
| The gap | Blocked, with errors |
| The gap and the row | Blocked, with an error |
| The gap, the row and the mark, or a mark in other words | **Passes** after a new review and approval |

The results are the same for a rule that builds on the marked one. The note tells people to keep the mark until the question is answered. But the first error names the row and the second one the mark, so somebody who follows them removes both. The pick then still stands in the decision log. Suggestion: a pick without a row is an error until it is withdrawn together with the answer that replaced it.

## Comparison with main

The scripts of main and of the pull request were run on the same notes, those of main. Readiness and revisions of all 454 rules, the missing cases and the state of each gap are identical. The pull request changes no existing test. All 278 tests, the link check, the handoff check and the hosted audit pass.

## Limits

- The cases use a small made-up vault, not a real gap. They show what can happen and not how often.
- One evaluator wrote them after reading the code.
- A script cannot tell whether a search was good, a result is careful or a pick is really the owner's. Brain says so too.
- No agent was run. How an agent handles a finished or an unfinished question needs a trial, which has not been approved.
- The list of the first release from PR 156 was not evaluated.
