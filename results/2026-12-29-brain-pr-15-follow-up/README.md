# Follow-up on Brain's shift-left fix

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 15](https://github.com/banking-lab/brain/pull/15)
- **Brain commits:** [`9448c70b1b123fb4ee971a3c158ec027093abfdb`](https://github.com/banking-lab/brain/commit/9448c70b1b123fb4ee971a3c158ec027093abfdb) (before), [`b7a09e79edac6dc2c3e68213ccbdf6718c29c6fc`](https://github.com/banking-lab/brain/commit/b7a09e79edac6dc2c3e68213ccbdf6718c29c6fc), [`e7aaa8897ef5ac11b698a2c357930a1814c2c0a4`](https://github.com/banking-lab/brain/commit/e7aaa8897ef5ac11b698a2c357930a1814c2c0a4)

The report below is as sent to Brain. The [evaluation log](../../docs/Evaluation-Log.md) says what Brain fixed afterwards. It follows the [first report](../2026-12-29-brain-pr-15/README.md).

Compared `e7aaa88` (brain PR 15 head, unmerged when checked) with `b7a09e7` and `9448c70` on 29 December 2026. No model was called.

## Verdict

Most of the fixes hold, and nothing found here should block the merge. Findings 1, 4, 5, 6 and 7 are fixed for every case we reported. Findings 2 and 3 are much better, but the looser evidence rule did let some empty records through. The stricter handoff and filler rules also added a few small regressions.

## Earlier findings

| Finding | Status | Evidence |
|---|---|---|
| 1. Handoff rejects ordinary text | Fixed, small remainder | All six reported false refusals now pass. `R2025` and `R155` are still read as rules, because R1 to R5 use that prefix. |
| 2. Filler accepted | Partly fixed | See below. |
| 3. Genuine evidence refused | Fixed for the reported evidence forms, except skill folders and queue IDs | See below. |
| 4. Governance notes not searched | Fixed | Sources with an empty lookup fell from 10 to 0. ACC-01 shows its governance notes. The only notes naming an ID that the lookup still omits are START.md, README.md and a skill, which its closing line says it does not search. |
| 5. Suggested lines cut off | Fixed | All eight matching lines are listed. |
| 6. Gaps in tests | Fixed | Both missed breakages are now caught, along with eight new ones. |
| 7. Claim about the old revision | Fixed | The log now says the test file cannot run on `9448c70`. |

The damaged index still gives the correct answer in 16 of 16 cases. Lifecycle line suggestions are unchanged at 2 of 22 problems and 8 of 20 unrelated sentences, as Brain says.

## Did loosening evidence trade one error for the other?

Partly. The first two rows are fresh records written before reading the new code. The last two repeat the previous set.

| Records | `b7a09e7` | `e7aaa88` |
|---|---|---|
| Fresh genuine records accepted | 5 of 15 | 15 of 15 |
| Fresh filler records refused | 7 of 15 | 10 of 15 |
| Earlier genuine records accepted | 10 of 25 | 17 of 25 |
| Earlier filler records refused | 7 of 11 | 10 of 11 |

Two of the five fresh filler records that pass now were refused before. One cites only a pull request number. The other cites only an ID, with "to be done" in the other fields.

## New findings, most important first

1. **Any number after `#` or `PR` counts as evidence.** "Step #1 was done", "PR 99999 shows it" and a pull request link to another repository all pass. `b7a09e7` refused all three. Brain documents that numbers are not checked offline, but the pattern can still be narrower. Suggestion: require `PR` or `pull request` before the number, and accept links only to banking-lab repositories.
2. **The Next task line can contradict itself.** Only its first ID is checked now. "`account-lifecycle` … Finished. Do `lifecycle-reconciliation` instead" passes, and `b7a09e7` refused it. Suggestion: refuse any other queue ID on that line, while still allowing words such as `next`.
3. **A copied record passes after a one-word change.** An exact copy with a new Task is now refused, but adding one word to Resume gets through. Suggestion: refuse a match on Counterexample and Evidence together.
4. **Some genuine wording is newly refused.** Words such as "result", "question", "case" and "next" count as filler. "Midnight result" and "Next case." are refused, and both passed before. "Pull request 13" without `#`, "PR-13" and an upper-case SHA are still refused as evidence.
5. **Handoff format and typing slips.** A colon or hyphen instead of the dash after "Next task" is now refused, with a message that does not mention the dash. A mistyped rule such as `AAC-01`, and `INV-42` used as a rule, now pass unnoticed.

Findings 3 to 5 are minor. More word lists would keep trading one error for the other, so we suggest fixing 1 and 2 and leaving the rest to the reviewer.

## Effect of PRs 16 and 18

We ran each version's scripts on each version's notes to separate code from content.

- **The code change alters no declared impact list.** Nine lists changed between the two heads: OPS-01, OPS-03, OPS-05, OPS-06, S079, S201, S202, S203 and S205. All nine come from the content, consistent with the new operational rule dependencies in PR 18.
- **The five additional sources come from the content**, not the code.
- **Reading cost:** draft output for the 23 specifications went from 20,940 to 20,675 words. The code removed 386 words and the content added 121. An `--impact` lookup is about 30 words longer.

## Open and limits

- Prose elsewhere in START.md that contradicts the queue still passes, as Brain records.
- Any effect on researchers or agents is unmeasured and needs an authorized model run.
- The new findings mostly come from targeted probes written after reading the code. They show what is possible, not how often it happens.
- One evaluator wrote and labeled the cases. Unseen cases are withheld.
- **Correction to our first report.** Our "only its Task reworded" probe had also added an ID to Evidence. We repeated it with a pure rewording: `b7a09e7` accepts it and `e7aaa88` refuses it, so the finding stands.

## Checks run

All 158 Brain tests, the link check, the handoff check and the delivery check pass at `e7aaa88`. Its hosted audit passed. Neither repository was changed.
