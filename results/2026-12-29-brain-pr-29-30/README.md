# Evaluation of Brain PRs 29 and 30

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 29](https://github.com/banking-lab/brain/pull/29) and [brain PR 30](https://github.com/banking-lab/brain/pull/30)
- **Brain commits:** [`c6c158864b29a85f729e014316d267d5911257e0`](https://github.com/banking-lab/brain/commit/c6c158864b29a85f729e014316d267d5911257e0) (before), [`645e87e9166c3fb5d1cf21d13565d3a197a98b13`](https://github.com/banking-lab/brain/commit/645e87e9166c3fb5d1cf21d13565d3a197a98b13), [`531f2cc274b6ada5bba1c1cbdcee2cba961c9f01`](https://github.com/banking-lab/brain/commit/531f2cc274b6ada5bba1c1cbdcee2cba961c9f01)

The report below is as sent to Brain. The [evaluation log](../../docs/Evaluation-Log.md) says what Brain fixed afterwards.

Compared `645e87e` (PR 29) and `531f2cc` (PR 30) with `c6c1588` on 29 December 2026. No model was called. Merges ran only in disposable clones, and nothing was written to GitHub. Results are for `531f2cc`, which contains both changes.

## Verdict

No reason to revert. The new commands and the log merge hid no change and lost no entry in our tests. Three things are worth fixing: `changes` can report success for a challenge that is not valid, `ids` can offer a number that was deleted, and only one of the three renewal texts says that a stale gap blocks conclusions.

## 1. `changes GAP`

**It hid no change.** We made 234 valid single-line edits across the vault and compared all seven gaps before and after each one. Whenever the recorded revision moved, the command either named an input or said "No listed input differs … Review it in full". It never named a change while the revision stayed the same. In a second sample, all 81 unnamed moves came only from shifted line numbers.

Checker code changes and unrebuildable revisions are reported as inconclusive. G015 and G016 are in that state now.

**It can look like clearance.** When the revision matches, the command prints "challenge is current" and exits 0, even if `--work` still finds the challenge invalid.

| Challenge with a matching revision and fresh attempts | `changes` | `--work` |
|---|---|---|
| Result is "objected" | exit 0, result shown | challenge outstanding |
| Challenge is older than an attempt | exit 0 | challenge predates attempt |
| No reframe ID in the objection | exit 0 | reframe ID required |

Suggestion: exit 0 only when `--work` also has no objection to the challenge, and print that objection. The code already exists in `review_flags`.

**Copied revisions pass.** If someone copies the new revisions into the challenge and attempts without reviewing anything, the command says nothing has changed. The printed warning forbids this, but nothing detects it. A delivery check could refuse a challenge whose revision changed while its date, objection and response did not.

**Small gap:** the suggested `git diff` does not show new files that are not yet added to Git. The list itself does name them.

## 2. `ids S E A`

**It works on the real repository.** With all pushed branches fetched, it offered S426, E382 and A482, one above the highest number in use. Across the history of main, no deleted number would have been offered again.

**When it can offer a used number**

| Where the number is | Offered again? |
|---|---|
| Row or prose on a fetched or local branch, or uncommitted here | No |
| Added and later deleted, with no mention left | Yes |
| Short range such as `A424–40` | Yes, inside the range |
| Only in a tag, a stash, a script or a remote other than `origin` | Yes |

The deleted case matters most, because "retired" numbers are what the command promises to avoid. Suggestion: also search the history of the governance tables, or require a retired number to stay listed in an archive.

**Clashes.** Conflicting new rows were reported whether committed or not, including against a newer main. Two limits:

- Amending your own pushed branch reports a clash with yourself until you push again.
- A clash is missed if the other branch has the number in a different governance table. This is in addition to the known gap for domain notes.

## 3. Merging Harness-Findings.md

**No entry was lost in 21 merges.** They covered records, table rows, headings, edits on one or both sides, missing final newlines and Windows line endings. The handoff check refused repeated Tasks, repeated HF rows and entries joined in a different order.

**One addition to the known gaps.** Two versions of a record pass if their Tasks differ only in punctuation, such as a missing full stop. Suggestion: compare Tasks by words, as the delivery check already does.

## 4. Source forms

- **Unmarked PDFs: complete.** All 27 unmarked PDF links are listed, including S079 and S374, which have no `.pdf` in the address. No other link is listed. Reviews that list one fell to 129 of 193 rules, with a median of 3.
- **Ordinary wording: better.** The phrases we reported now pass. Of 18 new phrases, 8 are still refused, such as "Withdrawal (form: Annex I)" and "Order form, text in Annex 4". The message now shows the words it found, so rewording is easy.
- **Wrong marks: 15 of 22 refused.** The 7 that pass include "Form scan", "Source form: ammending" and "Copy read, Form: ammending". Without a valid mark, a PDF stays on the unrecorded list. A scan or amending text that is not a PDF gets no reminder at all.

We suggest leaving the pattern as it is. More rules would trade one error for the other.

## 5. Do the three renewal texts agree?

They agree on the main point: renew a gap when you work on it or escalate it, and leave the others. They differ on what else an agent is told.

| Instruction | AGENTS.md | Blocker-Resolution | resolve-blocker skill |
|---|---|---|---|
| Renew only when working on or escalating the gap | Yes | Yes | Yes |
| A stale gap blocks conclusions about that gap | **No** | Yes | **No** |
| Renew in your own pull request | No | Yes, before handoff | Yes |
| Let nearby pull requests merge first | No | Yes | No |
| "Recheck after changes" limited to your gap | Yes | Not stated | **No, unqualified** |

1. **The safety half is missing from two texts.** An agent that reads only AGENTS.md learns to leave stale gaps alone, but not to avoid relying on them. Suggestion: add "Do not rely on a stale gap's conclusions" to AGENTS.md and the skill.
2. **"Working on" is unclear when a change makes other gaps stale.** Editing ACC-10 to ACC-12 made G002, G003, G004, G007 and G014 stale. Blocker-Resolution says to renew when "your own work covers the gap", which could mean all five or none. Suggestion: say that making a gap stale does not count as working on it, if that is the intent.
3. **The skill promises more than the command does.** It says to run `changes` if a challenge or an attempt is stale. For stale attempts with a current challenge, the command says it cannot explain them.

Whether agents follow this wording is unmeasured and needs an authorized model run.

## Limits

- The edit test sampled single-line changes. It did not try large combined edits.
- Most probes were written after reading the code, so their rates show what can happen, not how often.
- One evaluator wrote and labeled the cases and compared the three texts.

## Checks run

All 178 Brain tests, the link check and the handoff check pass at `531f2cc`. The hosted audit passed on both commits. Neither repository was changed.
