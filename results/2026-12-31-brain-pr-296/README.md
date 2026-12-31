# A data architect and thirteen design principles: PR 296

- **Date:** 2026-12-31. **Model run:** none.
- **Brain commit:** `aebe45f5746a5f7b6bc3ef80ab5b0d3905142226` ([PR 296](https://github.com/banking-lab/brain/pull/296)).
- **Follows:** our [report on PRs 293 and 283](../2026-12-31-brain-design-roles/README.md). Its scripts ran again at this commit.
- **Method:** the seven skills, the table of changes and the principles read against each other, and made-up records and changed principles run through Brain's checks in throwaway clones.

## Verdict

No reason to revert.

| Question | Answer |
|---|---|
| Does the data architect overlap with the others? | Yes, in at least four places, without harm. The borders to the technical and backend architects are drawn well |
| Does it leave gaps? | It closes several. But the table of changes does not call it for a cache or a store that is newly chosen |
| Must each role check a design against the principles? | Yes, by the text, for each role that is called. Nothing shows whether it did |
| Which findings on PR 293 still hold? | All of them, some with more weight |

## The data architect

**It closes gaps:** how a table changes while data are in it and how a bank goes back, how long each copy is kept, batch jobs and files, and what was known at an earlier time. For a new version the skills say who leads: the data architect on the store, the technical architect on whether the programs can carry it out.

**It overlaps**, for example in four places. The mark *same as another* covers them.

- *Words:* one meaning for each term (data), and the same words in data, messages and interface (backend).
- *Personal data:* kept too long in a log, a trace or a cache (data), and present there at all (security).
- *Copies:* every copy of a fact (data), and a state that two tables can tell differently (backend).
- *Twice or halfway:* a batch job (data), and messages, functions and steps (backend). The backend skill leaves "batch input" to the data architect.

**Gaps beside it:**

- *A cache or a database.* "A chosen product" calls technical and security. The data architect's first walk asks about "every copy", also in a cache, and DP10 names data and backend among its judges. Neither is called. The skill leaves "the choice of products" to the technical architect, but names caches among its own uses.
- *Speed.* DP11 wants a performant stack, and "a claim about speed has a measurement or the word *judgement*". No walk of any skill asks how fast the design must be or how much data it must hold. The technical architect counts round trips and waits, against no target.

## Checking the principles

**The text asks for it twice.** Each role "goes through the design principles one by one" and says *kept*, *broken* or *not my question*. A design counts only if each principle that applies "was judged *kept* or *broken* by every role to which the frame gave it". A role "may not give the last answer" for a principle it was given.

**Three things are missing.**

1. **The record does not ask for the answers.** It names the commit, the roles, what was not read and the findings. [principles.py](tries/principles.py) wrote made-up records of a finished review and ran the five checks. These pass without a warning: DP7 judged by nobody, no principle mentioned at all, and DP5 *broken* without a finding. An honest record passes too.
2. **The frame does not name the column *Judged by*.** It gives each principle "to the roles that must judge it, or says why it does not apply here". This probably means that column, and then its judges are called beside those of the table. The text does not say so, and the reason for *does not apply* need not go into the record. Somebody who follows only the table misses these judges in a later change:

   | Change | A judge that the table does not call |
   |---|---|
   | Functions of the interface | Security for DP13 |
   | A command line or an SDK | Solution for DP1 and DP9, technical for DP4 and DP11 |
   | A chosen store, cache or other product | Data and backend for DP10, developer experience for DP11 |
   | An AI agent as a user | Solution, frontend and developer experience for DP9 |
   | Screens | Developer experience for DP3, that the frontend uses only the SDK |
   | What a builder gets | Backend for DP6 and DP12 |

   We chose these by reading. The script prints every difference, and many of them do not matter. Two kinds of change have no row at all: settings and brand files (DP2), and what a bank receives (DP4).
3. **The skills can be read as asking for less.** Each says to check "each of the design principles that touches your question". The workflow says all of them, one by one, with *not my question* as an answer.

**The first review is probably not affected.** Its task and START.md speak of the seven roles for each part of the new design. Design-Review itself does not say that a part counts like a release.

**The list of principles is not guarded.** We took out DP7, removed its judges, changed the owner's words in it and wrote it down twice. The delivery check, `check_vault.py` and `research.py` pass each time without a warning. Only a person who reviews the pull request can see it. The decision log quotes only some of the words.

**Suggestion.** Let the column *Judged by* be the least that the frame calls, beside the table. Give the record one row for each principle and judge with *kept*, *broken* and its finding, or *does not apply* and the reason. The check that we suggested for roles and findings can then read these rows as well. Say in Design-Review that each part of the first release calls all roles.

## What holds of the findings on PR 293

| Finding | At this commit |
|---|---|
| A finding or a role can disappear | Holds. The same seven false records pass without a warning, now with seven roles. No script reads a review, and no task names it under `after` |
| A skipped principle leaves no trace | Holds, and now matters, because thirteen principles stand |
| Omissions, a new review that starts empty, notes that nobody read | Hold. These sentences did not change |
| Tables and messages do not call developer experience | Holds. The data architect now asks for one meaning, but not for a form that a machine can check |
| An AI agent as a user does not call developer experience | Holds, with more weight, because DP8 and DP9 name it as judge |
| Sign-in does not call frontend | Holds, with more weight, because of DP9 |
| A changed message does not always call security | Holds |
| Nobody asks about all 131 rules, a judge that fails a right bank, e-mails and letters, or standards | Holds |
| A small change costs all walks | Holds, and grew. There are 42 walks. A column now costs 12 and a function 13 or 19 |
| A new skill switches off two warnings | Holds. It happened again: PR 296 reports "missing skill data-architect" |
| `law_only` lets no gap escape | Holds. The table of ten gaps is the same |

One leftover: First-Build still waits for "the six roles", so a review without the data architect would meet its words.

## The comparison with one plain reader

The [plan](../2026-12-31-brain-design-roles/README.md#how-to-compare-six-roles-with-one-plain-reader) changes as follows. It is still not approved.

- Seven roles against seven plain sessions: a rehearsal, 7 plain sessions, then 21 more, so at most 29 runs instead of 25.
- Both sides get the principles in the frame. The earlier plan already gave both the same frame. Otherwise the roles could win because they know them.
- It waits for the new design, because the accepted one is being written again.

Only a model run can show whether the roles really go through all principles, and whether the data architect finds what the others miss.

## Limits

- One evaluator chose the inputs after reading the change. They show what can happen and not how often.
- Overlaps, gaps and which missing judge matters come from reading.
- We did not check whether the lab reads the owner's principles rightly, nor its comparison with the accepted design.
- PR 291, merged in between, was not evaluated.

## Repeat it

CLONE is the absolute path of a full clone of Brain at the commit above. The scripts leave it unchanged. Run from the root of evals.

```sh
python3 -B results/2026-12-31-brain-pr-296/tries/quotes.py CLONE
python3 -B results/2026-12-31-brain-pr-296/tries/principles.py CLONE
python3 -B results/2026-12-31-brain-design-roles/tries/design_review.py CLONE
python3 -B results/2026-12-31-brain-design-roles/tries/new_skill.py CLONE
python3 -B results/2026-12-31-brain-design-roles/tries/law_only.py CLONE
python3 -B results/2026-12-31-brain-design-roles/tries/mutants.py CLONE
python3 -B results/2026-12-31-brain-design-roles/tries/design_review.py CLONE --tests role
```

`design_review.py` and `new_skill.py` now use the commit that CLONE stands at, and add the data architect if its skill exists. Before, they were fixed to the commit of PR 293.
