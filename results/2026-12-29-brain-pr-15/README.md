# Evaluation of Brain's shift-left fix

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 15](https://github.com/banking-lab/brain/pull/15)
- **Brain commits:** [`9448c70b1b123fb4ee971a3c158ec027093abfdb`](https://github.com/banking-lab/brain/commit/9448c70b1b123fb4ee971a3c158ec027093abfdb) (before), [`b7a09e79edac6dc2c3e68213ccbdf6718c29c6fc`](https://github.com/banking-lab/brain/commit/b7a09e79edac6dc2c3e68213ccbdf6718c29c6fc)

The report below is as sent to Brain. The [evaluation log](../../docs/Evaluation-Log.md) says what Brain fixed afterwards. The [follow-up](../2026-12-29-brain-pr-15-follow-up/README.md) repeats most of these checks on a later commit and corrects how one probe in finding 2 was made.

Compared `b7a09e7` (brain PR 15, unmerged) with `9448c70` on 29 December 2026. All results come from running the two versions' commands. No model was called, so nothing here shows an effect on agents or researchers.

## Recommendation

Safe to merge from an evaluation standpoint. All five reported failures are fixed at command level and none of the probes found a wrong impact answer. Fix finding 1 first if possible, because it can block unrelated commits. The other findings can follow.

## Results by objective

| Area | `9448c70` | `b7a09e7` |
|---|---|---|
| Rules whose lookup omits other rules in the same note | 177 of 178 | 0 of 178 |
| Registered sources whose lookup is completely empty | 150 of 296 | 10 of 296 |
| Declared impact list changed for any ID | n/a | 0 of 479 |
| Correct answer from a damaged or locked index | 3 of 16 | 16 of 16 |
| Changes without a record that are refused | 3 of 8 | 8 of 8 |
| Empty, copied or unsupported records refused | 0 of 11 | 7 of 11 |
| Plausible genuine records refused | 2 of 25 | 15 of 25 |

- **ACC-01 and S091.** Resolved. ACC-01 now lists ACC-02 to ACC-07 as unlinked rules. S091 shows G002 and its citing note.
- **Damaged index.** Resolved for truncation, wrong schema, missing or swapped rows, valid but wrong JSON, and an exclusive lock. The old version returned a wrong answer without warning in two of these cases. Six simultaneous first runs also agreed.
- **Stale handoff.** All eight structural mismatches tried were refused, such as a finished, blocked or unknown next task. Three contradictions written in prose were accepted.

## Lifecycle wording

Brain's proposed split is right, and the old measure must be retired. The question now prints for every draft, so its presence earns no detection credit.

| Measure on fresh cases | `9448c70` | `b7a09e7` |
|---|---|---|
| Question present, 22 problem sentences | 2 | 22 |
| Question present, 20 unrelated sentences | 8 | 20 |
| Line suggested, 22 problem sentences | 2 | 2 |
| Line suggested, 20 unrelated sentences | 8 | 8 |

The suggestions did not improve. They found 2 of 22 problems, and only 2 of 10 suggestions were relevant. In the real specifications, one reader judged about 13 of 37 matched lines to concern an account or permission change. Many others were "freeze the run" or "close match".

Reading cost moved both ways. Output for the 23 specification notes fell from 36,157 to 20,940 words, because prompts no longer repeat. A one-line irrelevant draft rose from 146 to 309 words. `--review ACC-01` rose from 195 to 350 words. Two larger scopes, INS-06 and SCT-05, rose by about 11 to 12 percent.

## Findings, most important first

1. **Regression: the handoff check rejects ordinary text.** Mentioning SHA-256, ISO-20022, PR-15, R2026 or CT-01 anywhere in START.md fails as an "unknown rule". Validation runs this check, so it would fail commits and CI. Quoting the `next` command on the Next task line also fails. Suggestion: only treat an ID as a rule if its prefix exists in the coverage matrix, and reuse the exceptions `research.py` already has.
2. **The delivery check still accepts filler.** Accepted examples include `Task: tbd tbd … Evidence: see README.md`, the template with one word added per field, an old record with only its Task reworded, and a record citing START.md itself. Suggestion: compare all fields with earlier records, and require evidence other than the record's own file and the exempt files.
3. **It refuses reasonable evidence.** Refused forms include a pull request link, commit SHA, test name, bare file name such as `test_shift_left.py`, relative Markdown link and `./` path. "Resume: None." and "Disposition: Isolated error" are refused too. The message says what to change, so the cost is a retry, but it rewards adding any valid file name. Of the three records that predate this change, none would pass today.
4. **Related notes in governance and decisions are not searched.** Knowledge-Gaps names ACC-01 under G006, but the lookup does not show it. The ten sources that still look empty are all cited only in governance notes. The "not clearance" wording helps. Naming the folders not searched would help more.
5. **Long suggestion lists can hide the relevant line.** Only five locations are shown. With seven unrelated matches first, the real one appeared only as part of "and 3 more".
6. **Two gaps in Brain's tests.** Nine of eleven deliberate breakages were caught. Exempting the real `research.yml` workflow was missed by `test_shift_left.py`, and dropping the "and N more" count was missed by the full suite.
7. **One claim cannot be reproduced as written.** The findings log says `test_shift_left.py` reproduces each failure on `9448c70`. Run there, that file stops at import because `PROMPTS` does not exist yet. Our own probes do confirm the failures. Suggestion: reword it, or point to command-level probes.

## Open question

Whether always asking helps a researcher find more lifecycle defects, or skim more, is unmeasured. It needs an authorized model run with matched conditions, scored on defects found in seeded drafts plus false reports and reading time.

## Limits

- Lifecycle cases were written before reading the fix or its tests. The index, delivery and handoff probes were written after reading the fix's code, so they are targeted attacks and their rates do not estimate everyday behavior.
- One evaluator wrote and labeled the cases. The genuine-record set deliberately varies format.
- The same-note result largely follows from how the fix works. Rules related in meaning but in different notes were not measured.
- Unseen lifecycle sentences are withheld on purpose.

## Checks run

Brain's tests pass on both versions (133 and 153). Its hosted audit passed on `b7a09e7`. `make check` passed in evals. The NVIDIA schema check passed for shift-left and analyze-impact at both revisions, which says nothing about their effect. Neither repository was changed.
