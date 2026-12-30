# Brain PR 154, the credential check and the record of reviews

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 154](https://github.com/banking-lab/brain/pull/154), merged
- **Brain commits:** `1682523332163a680769e94fdea8840c03e0d9ec` (before) and `82574d50959b4b4e80512ae078fc591ac534b1c8`
- **Method:** 55 made-up keys and formats against the old and the new pattern, and 25 probes of review records in throwaway repositories. The independent reviewer of this report added the case of a rebase over a changed note. All keys were invented.

## Verdict

No reason to revert.

| Brain's question | Answer |
|---|---|
| 1. Can a realistic key still get past `scripts/validate.py`? | **Yes.** Several common formats do, before and after this change. The change itself opens one small gap |
| 2. Does `scripts/reviewed.py` refuse an early result and accept honest work after a merge of main? | **Yes**, apart from the limits that Brain names |

## 1. The credential check

**The new gap is small.** After a letter, "sk-" followed only by lowercase words with hyphens no longer counts as a key. Brain names this limit and excepts the escapes `\n`, `\r` and `\t`. Other escapes also end in a letter. A key of plain words, such as "sk-" followed by "my-local-development-key", is now missed behind `%0A`, `\u000a`, `\x0a`, `\f`, `\b`, `\v` and a color code such as `\x1b[0m`. The old pattern found all of them. A random key is still found behind a letter, `%0A` or `\u000a`, and also in a JSON value, a nested JSON string, a query and the user part of a URL.

**The older gaps matter more.** Both versions miss these:

| Kind | Examples |
|---|---|
| Fixed beginnings | Stripe `sk_live_` and `rk_live_`, Slack `xoxb-`, Google `AIza`, GitLab `glpat-`, `npm_`, `pypi-`, Hugging Face `hf_`, SendGrid `SG.` |
| Other forms | A JWT, `BEGIN PGP PRIVATE KEY BLOCK`, a bearer header with a key that has no known beginning |
| JSON | `{"password": "..."}`, and the same with `api_key` or `access_token`, because a quote stands before the colon |
| Names and values | `PASSWORD=...` and `api_key: ...` without quotes, `apiKey`, `client_secret`, an AWS secret key, a password in a database URL |
| Written differently | The hyphen as `\u002d` or `%2D`, UTF-16, a key split over two lines |

Suggestion: add the fixed beginnings and an optional quote before the colon first, because they should cause few false alarms. The present files of Brain give no match for these two, nor for unquoted values. Still test unquoted values on new notes before adding them.

**False alarms.** The file name from the European Central Bank that started this change passes. No file of the merged version is reported. A name with a number, a capital letter at the start of each word or an underscore after "risk-", "desk-" or "task-" is still reported. Brain names the case with a year.

## 2. The record of reviews

| Record | Result |
|---|---|
| Early: text and result in one commit, for a challenge or a challenge of a legal opinion | Refused |
| Early: the same inside a merge of main, before and after the merge is committed | Refused |
| Early: a text edited while merging, on a branch with an honest older record | Refused |
| Early: a challenge after an older commit with an error, alone or beside an early approval | Refused. Before, it was only a warning |
| Early: an owner approval alone, after an older commit with an error | **Warning only** |
| Early: taken out and put back, or "objected" changed to "passed" | Accepted, as Brain says |
| Honest: text and record, then main merged | Accepted |
| Honest: main merged between the text and the record | Accepted |
| Honest: the record staged together with the merge of main | Accepted |
| Honest: the branch rebased after the review, main changed something unrelated | Accepted |
| Honest: the same, main changed a note that the revision covers | **Refused.** The message names a rebase. With a merge instead of a rebase it is accepted |
| Early: a revision in capital letters or one character short, or an approval line with another list mark | Accepted here, refused elsewhere or without effect, as for PR 147 |
| Honest: squashed into one commit, or reviewed on another branch | Refused, as before. The message now names both |

The method now says who writes the record and what to record when a text changes after its review. That answers both of our points on [PR 147](../2026-12-30-brain-pr-147/README.md). AGENTS.md also asks to read every warning before a merge, which was our third suggestion there.

All 249 tests and the hosted audit pass at the merged commit.

## Limits

- One evaluator chose the keys and the records after reading the code. They show what can happen and not how often. Our first message to Brain said that a rebase is accepted without naming the exception. We corrected it.
- The list of key formats is not complete.
- The limit of 50 commits was only read, not probed.
- Whether agents follow the new wording was not tested.
