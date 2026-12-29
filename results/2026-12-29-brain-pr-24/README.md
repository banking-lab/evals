# Evaluation of Brain PR 24

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 24](https://github.com/banking-lab/brain/pull/24)
- **Brain commits:** [`d5a6325f8b2c1541002ace7503256a1ca077e1e2`](https://github.com/banking-lab/brain/commit/d5a6325f8b2c1541002ace7503256a1ca077e1e2) (before), [`4add3424e4facac6fa871d085d575450ce25999d`](https://github.com/banking-lab/brain/commit/4add3424e4facac6fa871d085d575450ce25999d)

The report below is as sent to Brain. The [evaluation log](../../docs/Evaluation-Log.md) says what Brain fixed afterwards.

Compared `4add342` with `d5a6325` on 29 December 2026. No model was called, and `finish.py` ran only against stubbed Git and GitHub.

## Verdict

The PR 21 findings are resolved and there is no reason to revert. Two follow-ups are worth making. Some PDF links get no reminder at all, and the check for mistyped marks also refuses ordinary phrases, which stops the research commands.

## 1. Page images and source marks

**Marked sources: complete.** We compared all 188 scoped reviews with our own reading of the matrix. 27 scopes include a marked source, directly or through prerequisites, and exactly those 27 ask for the page image. MAD-06 now asks about S251 and S258. It is the only rule that cites a marked source directly.

**Some PDFs get no reminder.** The "no recorded form" line looks for `.pdf` in the link. Nine sources link to a PDF without it, such as `/TXT/PDF/?uri=`. They appear neither as marked nor as unrecorded. Five of them (S051, S077, S078, S079 and S277) are cited by 43 rules. Suggestion: match `pdf` anywhere in the link, ignoring case.

**The reminder may become background noise.** 167 of 188 scoped reviews now list PDFs without a form, with a median of 9 and at most 57. This shrinks only as forms are recorded. Suggestion: start with the PDFs cited by the most rules.

**Mistyped marks: mostly caught, but genuine wording is refused too.**

| Text added to a source's scope | Result |
|---|---|
| 23 mistyped marks | 17 refused, 6 passed, such as `Fom: scan` and `Type: scan` |
| 18 genuine phrases, chosen to test the pattern | 10 refused |

Refused phrases include "Read from text layer", "Articles copied from amending act" and "Claim form: Annex II". No scope text in the registry's history would have been refused, so this has not happened yet. When it does, `--impact`, `assess` and `next` all stop until the text is reworded. The message names the source and the accepted marks, but not the phrase that caused it.

Suggestion: drop the `from` match and only refuse `form` followed by a colon, semicolon or equals sign near the end of the scope. That gives up `From: scan`, which is a smaller loss than blocking plain English. Printing the matched words would also help.

## 2. The four gap lists

**Complete.** Separate code rebuilt the direct, prerequisite and evidence-record lists for all 509 rules, sources and gaps. There were no differences, including the rules named after "via".

**The survey explanation is confirmed.** All 51 sources with a survey link are cited in Sepa-Instant-Country-Review. All 66 registered sources cited there appear as survey background or as an evidence record for G002. This closes the difference we could not explain last time.

**Labels are clear, with one exception.** "Open gaps, direct" does not say what direct means. For a source it means gaps on the rules it supports. Suggestion: "Open gaps on this rule, or on rules this source supports".

The S326 lookup grew from 100 to 163 words. Scoped reviews of MAD-06, ACC-01 and SCT-05 grew by 20 to 52 words.

## 3. Merge guard

**It holds.** `finish.py` is unchanged since PR 21. The same 22 situations gave the same results, and nothing unsafe was merged after a stale reply. Brain's new test now covers success, a draft, a fork and a moved base after a stale reply.

## 4. Next task check

**It catches the reported case.** Hyphenated names in backticks that are not in the queue are refused, and the message names them.

**Some normal text is refused too.** Of 17 ordinary additions, 12 pass, including skill names, paths, commands and branch names with a slash. Five fail: `pre-commit` with `pre-push`, `in-progress`, `fetch-depth`, `task-name` and `ubuntu-24-04`. `d5a6325` accepted all of them. This affects only the Next task line, and removing the backticks fixes it.

**Other spellings still pass.** Examples are a single word, underscores, capitals, bold, quotation marks or no backticks. We suggest leaving this as it is, because a stricter pattern would refuse more normal text.

## Open question

We agree with Brain's design for the method comparison. Reader and method should vary separately, on unseen rule corrections, with some corrections that contain no defect so that false reports count. It needs an authorized model run and remains unmeasured.

## Limits

- Genuine phrases and Next task additions were written after reading the patterns. They show what can happen, not how often.
- Our check confirms that marked sources trigger the reminder. It does not confirm that every scan or amending text has been marked.
- One evaluator wrote and labeled the cases.

## Checks run

All 165 Brain tests, the link check and the handoff check pass at `4add342`. Its hosted audit passed. Neither repository was changed.
