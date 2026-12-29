# Evaluation of Brain PR 21

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 21](https://github.com/banking-lab/brain/pull/21)
- **Brain commits:** [`ceafb0bfa422d2f97bac92ea4f8ef7d73c5c10fd`](https://github.com/banking-lab/brain/commit/ceafb0bfa422d2f97bac92ea4f8ef7d73c5c10fd) (before), [`6c519e9468d92cb4098cb7b6fe1a4bfc9c7212b8`](https://github.com/banking-lab/brain/commit/6c519e9468d92cb4098cb7b6fe1a4bfc9c7212b8)

The report below is as sent to Brain. The [evaluation log](../../docs/Evaluation-Log.md) says what Brain fixed afterwards.

Compared `6c519e9` with `ceafb0b` on 29 December 2026. No model was called. `finish.py` ran only against stubbed Git and GitHub, so nothing could be pushed or merged.

## Verdict

No reason to revert. The gap lookup is complete for the relations it names, and the merge guard still stops every unsafe case tried. The main weakness is the page-image question: it reaches drafts, but almost never the review of indexed rules.

## 1. Gaps reached through prerequisites

**Complete.** We rebuilt the expected gaps from the note tables with separate code. At `ceafb0b`, 52 of 309 sources lacked a gap they should show. At `6c519e9`, none do. S326 went from no gaps to G002, G003, G004, G014 and G015. No source lost a gap.

**Some noise.** The change adds 86 gap links, and 52 of them are G015. That gap directly affects four rules, but 67 of 188 rules reach it through prerequisites. As a result 62 sources now show G015, 52 of them only through prerequisites. Of the added links, 41 are one step away and 45 are two to seven steps away.

The output puts direct and distant gaps in one list, so a reader cannot tell them apart. Suggestion: print them separately, for example "Direct: G003. Through prerequisites: G015 via ACC-11". That keeps the lookup complete.

## 2. Waiting for GitHub in finish.py

**The guard holds.** We ran 22 situations against both versions.

- A merge was requested only when the final reply showed the reviewed commit, the current base, a non-draft pull request and this repository.
- After a stale reply, the merge still stopped if the pull request had become a draft, closed, moved to another base, or came from a fork or a deleted fork.
- An attested old commit was never merged, even while GitHub still reported it.
- Every merge request named the exact reviewed commit.
- Merging never pushed anything.

The intended change works: deliveries and merges that stopped on a stale reply now finish once GitHub catches up. A commit that never matches stops after 15 seconds of waiting, plus request time.

Two small points:

- A stale base is not retried. If GitHub reports the right commit but an old base, the command stops at once, as before. That is safe, only inconvenient.
- Brain's new test covers delivery only. Suggestion: add a merge after a stale reply, ending in a draft, a fork and success.

## 3. The page-image question

| Where | Does it appear? |
|---|---|
| Draft review | Always, whatever the draft says |
| verify-sources skill | Yes, limited to scans and amending texts |
| Scoped review of an indexed rule | For 1 of 188 rules (DLT-17) |
| Manual checklist in Draft-Review.md | No |

**It misses the case that prompted it.** S251 is the amending scan with struck-through words, and MAD-06 relies on it. `--review MAD-06` does not ask the question. Scoped review prints the authority question only when a rule has no authority case, and nearly all have one.

**Cost is small.** A neutral draft grows from 309 to 323 words and the skill from 301 to 337. Scoped review output for the three rules measured did not change. In drafts, the question always appears, so its presence says nothing about relevance.

Suggestion: mark scans and amending texts in the source registry, then ask the question for rules that cite one. That would reach MAD-06 without asking everyone. Also add it to the manual checklist, which people use without Python.

Whether it makes a researcher look at the page is unmeasured and needs an authorized model run.

## Earlier follow-up findings

Both are fixed in PR 15 as merged (`26310be`), and still fixed at `6c519e9`.

- **Evidence numbers.** "Step #1 was done" and pull request links to other repositories are refused. References to Banking Lab pull requests pass, including "pull request 21" without `#`. "PR 99999" still passes, which Brain documents as not checked offline.
- **Next task line.** Naming a second queue ID is refused, with or without backticks. Words such as `next` are still allowed. Redirecting to an ID that is not in the queue still passes, which is minor.

## Limits

- The gap check covers declared relations, not whether a gap truly matters to a source.
- Our gap check differed from the tool in two harmless ways, both the same before and after this change. It expected G014 for S171 because one evidence row names S171 only in its description. It also did not predict G002 on 51 sources, and we did not trace where the tool gets those links.
- The stub shows how `finish.py` reacts to replies, not how GitHub behaves.
- One evaluator wrote the cases, after reading the change.

## Checks run

All 160 Brain tests, the link check and the handoff check pass at `6c519e9`. Its hosted audit passed. Neither repository was changed.
