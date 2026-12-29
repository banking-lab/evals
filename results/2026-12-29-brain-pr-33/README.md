# Evaluation of Brain PR 33

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 33](https://github.com/banking-lab/brain/pull/33)
- **Brain commits:** [`9d58897b9d177f0850d788a4948805539084ac1b`](https://github.com/banking-lab/brain/commit/9d58897b9d177f0850d788a4948805539084ac1b) (before), [`632dbda928ccc9dc6321d4d0e5f4ac7a9728b63b`](https://github.com/banking-lab/brain/commit/632dbda928ccc9dc6321d4d0e5f4ac7a9728b63b)

The report below is as sent to Brain. The [evaluation log](../../docs/Evaluation-Log.md) says what Brain fixed afterwards.

Compared `632dbda` with `9d58897` on 29 December 2026. No model was called. Merges and invented records existed only in disposable clones, and nothing was written to GitHub.

## Verdict

The findings on PRs 29 and 30 are resolved, and there is no reason to revert. The three renewal texts now agree. What remains is small: a slightly changed author name counts as another reviewer, and most short ranges are still not recognised.

## 1. `changes GAP`

**Invalid challenges no longer read as usable.** With a matching revision and fresh attempts, each of these now exits 2 and prints the reason:

- result "objected"
- older than an attempt
- reviewed by the author, also with different case or spacing
- no reframe ID, an invented one or one from another gap

A challenge dated in the future and a gap with two challenge rows are refused as invalid records. A valid renewal still exits 0.

**One way around the author check.** The author's name with a full stop or "(agent)" added counts as a different reviewer, and the command exits 0. The check itself is older than this change and also affects `--work`. Suggestion: compare names by words and flag a reviewer whose name contains the author's.

**Stale attempts are explained from their own revision.** This worked when only the attempts were stale, and when the challenge and attempts had moved separately, as in G016 today. When one commit holds two states, the part that can be rebuilt is explained and the rest is reported as inconclusive. G002 shows this correctly on the real repository.

## 2. Refusal of copied revisions

**It catches copies.** In our 16 copy probes:

| Result | Copies |
|---|---|
| Refused | 8, covering a challenge, an attempt edited in place and an opinion challenge, also with a new date, reviewer, result, case or bold text |
| Named for the reviewer | 4, all copied under a new ID |
| Passed | 4 |

The four that pass are one added word (known), reordered words, objection and response swapped, and a duplicate row with new text. `--impact` and the other research commands refuse that last one separately. We suggest no change, because closing the others would add rules without proving a recheck.

**It blocks little honest work.** We replayed all 21 changes to these tables on main and 29 pull requests.

- None of the challenge renewals was refused.
- One pull request was refused, PR 23, for editing attempts in place. Brain had already found this.
- One had attempts named, PR 31, with 13. Again as Brain reported.

Two honest edits are refused in our probes: correcting a wrongly recorded revision, and a change of symbols only, such as `<` to `>`. One added sentence solves both, and the message says to record what changed. An attempt with new evidence but the same action text is named, not refused.

## 3. `ids`

| Where the number is | Offered again at `632dbda`? |
|---|---|
| Deleted row in a governance table, also after a merge | No |
| Only in a tag, a stash or another remote | No |
| Range with an en dash and no spaces, such as `A424–40` | No |
| Range written `A424-40`, `A424—40`, `A424 – 40` or `A424 to 40` | **Yes** |
| Deleted from prose, or only in a script or text file | Yes |
| Deleted rule row in a domain note (known) | Yes |
| Only on a branch deleted before it was fetched | Yes, nothing local can show it |

- **Ranges:** suggestion: also accept a hyphen, an em dash and optional spaces.
- **One overcount:** `A100–2026` is read as a range ending at 2026, so the next number offered is A2027. Suggestion: ignore an ending with more digits than the start.
- **Clashes:** the same new ID in a different governance table is now reported, and amending your own pushed branch no longer reports a clash. It still does if the branch was pushed under another name or HEAD is detached.
- **Speed:** searching history raises the run from about 0.6 to 0.8 seconds.

## 4. Do the three texts agree?

Yes, on every point that differed before.

| Instruction | AGENTS.md | Blocker-Resolution | resolve-blocker skill |
|---|---|---|---|
| Draw no conclusion from stale records | Yes | Yes | Yes |
| Recheck only after changes to your gap | Yes | Yes, by its renewal rule | Yes |
| Making a gap stale is not working on it | Yes | Yes | Refers to Blocker-Resolution |
| Renew in the pull request that works on it | Yes | Yes | Refers to Blocker-Resolution |

One gap is shared by all three. They forbid conclusions from stale records, but do not mention a challenge that is objected and not stale. The command does treat that as unusable. Suggestion: say "stale or objected" in AGENTS.md and the skill.

## Findings log

We repeated the 21 merges. No entry was lost, and a Task repeated with different punctuation is now refused.

## Open questions

Both need an authorized model run and remain unmeasured. For the stage by stage reading, we agree with using drafts neither reader has seen. The three added questions and the stage by stage method should also vary separately, or a difference could not be traced to either.

## Limits

- Probes were written after reading the code. They show what can happen, not how often.
- The comparison of the three texts is one reader's judgment.

## Checks run

All 187 Brain tests, the link check, the handoff check and the delivery check pass at `632dbda`. The hosted audit passed. Neither repository was changed.
