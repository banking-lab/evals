# Six design roles and the exemption for questions of law: PRs 293 and 283

- **Date:** 2026-12-31. **Model run:** none.
- **Brain commits:** `157fe04457d9703e3ff44666861792fc8c6f3e9f` ([PR 293](https://github.com/banking-lab/brain/pull/293)) for everything. The gap table of PR 283 also at its own merge, `c1c56111392bcc5c183886f00eac2d712046e5c4` ([PR 283](https://github.com/banking-lab/brain/pull/283)).
- **Earlier reports:** none on either change.
- **Later:** [PR 296](../2026-12-31-brain-pr-296/README.md) added a seventh role and the principles. That report says which findings below still hold.
- **Method:** made-up review records run through Brain's checks in throwaway clones, `law_only` tried in memory on Brain's real gaps and studies, and the six skills and the workflow read against each other. We set our own criteria and included Brain's questions.

## Verdict

No reason to revert either change.

| Question | Answer |
|---|---|
| Does a gap that needs tests now escape them (PR 283)? | No. Only G004 changes, as Brain says, and it is a question of law |
| Can a finding or an objecting role be dropped unnoticed (PR 293)? | Yes. Seven of seven false records pass every check without a warning. No script reads a design review |
| Do the roles leave gaps? | Few in the skills. A whole release calls all six. In three places a later change that falls under one row only does not call a role whose skill asks about it |
| Do they overlap? | Yes, in three places. That costs reading and does no harm |
| Does the workflow stop honest work? | A finished honest record passes. A small change still costs all walks of each role that is called |
| Do six roles find more than one reader? | Unknown. Only a model run can tell. The plan is below |

## PR 293, the six roles

### A finding or a role can disappear

[design_review.py](tries/design_review.py) writes a made-up record of a review, marks the task `first-release-design-review` as done, and runs the delivery check, `check_vault.py`, `research.py`, the handoff check and `release.py`.

| Made-up record | Result |
|---|---|
| Every role passed, SEC-3 corrected and read again (honest) | Passes, as it should |
| SEC-3 is confirmed and open. The next commit takes its row out and says *reviewed* | Passes |
| Security objects. The next commit takes the role out and says *reviewed* | Passes |
| SEC-3 stays open and security still objects, yet the note says *reviewed* | Passes |
| SEC-3 moves from *before the next step* to *later*, without a reason | Passes |
| Only two of the six roles ever reported | Passes |
| The plain reader, whom the task asks for, is missing | Passes |
| There is no review note. The task is only marked done | Passes |

None gives a warning. For the record without the security role we also ran all of Brain's unit tests, and they pass. Brain says itself that its script only checks that the six files are there, so this shows a known limit and breaks no claim. It matters because the small trial is meant to wait for this review, and no task in the queue names it under `after`.

The task is *blocked* today, until the owner gives the design principles or lets the review start without them. The tries take that condition out, as somebody who finishes the task would, and no check asks why.

The text itself leaves six ways to lose something, also for an honest person who runs the review:

1. **Nobody else holds the first report.** One person collects, judges and writes the record. The record names each finding, but not what each role handed in, nor who ran the review and who wrote the design.
2. **Only a refusal goes back to the role.** Step 4 has four marks. The role "sees the reason if it is refused". The text does not say whether *already accepted* and *same as another* are refusals, and nothing says that a role hears of a changed *When*. A merged finding can lose the half that was different.
3. **A finding without a course of events leaves the record.** A finding needs a concrete course of events "or two builders who read the text differently". Otherwise it "is an opinion and stands in a separate list". The record does not ask for that list. Yet three skills call an omission a finding: a decision "that the design does not mention", "a field that no rule or function uses" and "a fact without a function". An omission that fits neither form can leave the record.
4. **A new review starts empty.** After a third round with a finding the part is *not reviewed* and "then starts as a new review". Nothing carries the open findings over. This is the second question of PR 235 again.
5. **A note that nobody read does not stop the review.** The record names "what was not read". The condition says that every role "has read the present text". It is not clear which counts if all of them skipped the same note.
6. **A skipped design principle leaves no trace.** Each role must judge every principle that the frame gave to it. The record does not ask for these judgments. No principle is recorded yet, so this matters later.

**Suggestion.** Commit each role's report as it was handed in before anybody judges it. Give the record one row for each role with its result, commit, number of findings and judged principles, and one row for each finding with its first and present *When*. Then let the delivery check refuse a review task marked done if a role is missing or objects, if a finding of an earlier commit has no row, or if a finding for the next step is open. Give the handover of the trial a task that names the review under `after`.

### Gaps and overlaps

By reading we compared the 35 walks of the six skills with the ten rows of **Who reviews what**.

**A skill has the question, but the table does not call it.** This concerns a later change that falls under this one row only. A release calls all six roles, so the first planned review is not affected.

| Change | Called | Not called, although its skill asks |
|---|---|---|
| "An AI agent as a user" | Security, backend | Developer experience. One of its three users is "an AI agent that works through the interface" |
| "Tables, states, bookings, messages" | Backend, sometimes security | Developer experience. Its second walk looks for one checkable form of "functions, messages, events, tables and texts" |
| "Sign-in, rights, keys" | Security, backend | Frontend. Its fifth walk asks how "sign-in, session and protection against foreign pages work in the browser". It comes in only if a screen changes too |

A replayed message is a fourth, smaller case. Freshness is a question of security, and a changed message calls security only if a right, a key or personal data is touched. "When in doubt ask one role more" softens all four.

**No role has the question:**

- *All rules.* The backend architect takes "the rules of one payment". Nobody samples the other rules of the 131 in First-Release-Trace. `release.py` checks that each has a place, not that the place is right.
- *A judge that fails a right bank.* The solution architect names "one wrong bank that would still pass". No walk asks the opposite. The design has correct controls that must pass, so this would show later, once the judge is built.
- *E-mails, letters and contracts.* The table names "screens and their texts" only.
- *Standards.* The frontend architect must "name the standard" for a fault in access. The field *Against what* allows a rule, a decision, a principle, an accepted text or a product's document, and no standard.

**Overlaps:** a program that stops between two steps (technical and backend), two builders who read a text differently (technical, backend and developer experience), and what a caller gets after an error (backend, developer experience and frontend). The mark *same as another* covers them.

### Honest work

- The honest record passes, and *nothing found* is accepted as a good result.
- A new column in one table calls for all six walks of the backend architect, and one function for twelve or eighteen. The text does not say that a role may limit its walks to what changed. Suggestion: let it leave out a walk with a reason.
- The seven notes of the technical design hold 30,212 words. Six roles and a plain reader read them seven times in the first round, before any rule or accepted note. Later rounds read only what a correction touches.
- A finding in the third round that must be settled before the next step ends the review as *not reviewed*, even if it is easy to correct.

### A new skill switches off two warnings

`research.py` now lists the six new skills. The delivery check loads main with the list of the branch, does not find the files there, and says "Whether approved sets stop counting was not checked: missing skill solution-architect". The same holds for sets that start to count. The pull request says so, and the hosted run shows it.

We tried it with a made-up skill ([new_skill.py](tries/new_skill.py)). A withdrawn approval of STK-01 is named without the skill and not named with it. An edit that undoes 22 approvals is still refused in both cases, but the changed place is then missing. So the hard stop holds, and the hints are lost whenever a change adds a skill. Suggestion: leave a missing skill out of the errors when an older commit is loaded, or add skills in a pull request of their own.

## PR 283, questions of law

`law_only` now exempts a question of law from a sandbox and test runs if its only studies are of the kind *reference*. [law_only.py](tries/law_only.py) compares the old and new rule.

- **No gap escapes.** Of the ten open gaps only G004 changes, from four test tasks to none. The work lists of the other nine are the same. This holds at both commits.
- **Each other condition still works.** With another class, without the reason in Simulation-Review, with an experiment, with a plan or with a question marked *behavior*, four test tasks return for G004. A second study of any other kind brings back three or four.
- **The document stays due.** I026 must still be dealt with.
- **Brain's test is good.** It notices nine of ten wrong versions ([mutants.py](tries/mutants.py)). The tenth drops the condition DEFER and changes nothing by our reading, because an experiment without open tasks always has a plan, and a plan ends the exemption anyway.

Three limits, none urgent:

1. **The mark decides, not the text.** If the four other studies of G014 were marked *reference* and X003 were taken out, G014 would be exempt too. The old rule had the same way out by deleting the studies, and the attempts for the studies stay due. A reviewer should look at a changed mark.
2. **A question about software marked *operational* still gets no test search.** We reported this for PR 242. It is now also true for a gap with documents. "Does the software of the banks send a lost message again?" beside G004 brings no sandbox, open-source or test search. Only the attempt for the question itself is due.
3. **It still asks too much elsewhere.** A help page marked *support*, such as I001, was also only read, and brings all four tasks back. The same holds for I022 and I023 of G014, which say that nothing suitable was found. Brain has noted the second as open. Suggestion: let the exemption depend on whether anything was run, not on the kind of source.

## How to compare six roles with one plain reader

This is a plan. Nothing has run, and it needs the owner's approval.

**What the first use in Brain cannot show.** It sets six sessions beside one. If the six find more, the cause may be six times the reading and not the roles. The IDs, such as SEC-3, tell whoever judges the findings where each came from. Only a list of faults known beforehand shows what everybody missed. And "if a role brings nothing in two releases, drop it" punishes a role for a good design.

**What Brain can do now without extra cost:** remove the IDs and mix the findings before they are judged, keep refused and needless findings in the count, and record the reading and time of each session. Report the result as an observation of one design.

**The trial:**

| Part | Choice |
|---|---|
| Design | The public technical design at one commit, in two versions. Each holds 18 planted faults, and the places of the other version's faults stay correct in it |
| Faults | Written from the rules, the decisions and the products' documents, not from the walks. A third of them belong to no role or to two. The key stays private |
| Arms | *Roles:* six sessions, one for each skill. *Plain:* six sessions without a role, each with the same frame, form and limits. One plain session alone is the single good reader |
| Same for both | Model, commit, reading access, at most ten findings for each session. Neither sees the other or this plan |
| Judging | One reader counts step 1 for the stopping rule and takes no further part. For the result, others judge all findings of both arms afresh, mixed, without IDs or words that reveal the role. Two readers mark each as planted, other true fault, needless or opinion. A third settles differences |
| Main measure | Planted faults found by the six roles together against six plain sessions together |
| Also | The average of one plain session, needless findings, true faults found by one role only, tokens and time |

| Step | Runs | Go on if |
|---|---:|---|
| Rehearsal | 1 | The answer can be read and the cost is known |
| 1. Six plain sessions on version A | 6 | Together they miss at least 4 of 18. Otherwise stop: plain readers suffice for such faults |
| 2. Six roles on A, then both arms on B | 18 | |

That is at most 25 runs. The rule is an exact paired test over the 36 faults at 5%. If plain readers find half, it would show a rise to 80% in about 7 of 10 such trials and to 90% in about 19 of 20. A rise from 60% to 80% would show in only about 4 of 10. This assumes that faults are independent, which is generous. Each arm also reads each version only once as a group of six, so a clear result holds for these sessions and faults. Another six sessions could differ. We have no measured cost for so long a text, so the rehearsal must give it before the other runs are approved.

| Result | Advice |
|---|---|
| Roles find more than six plain sessions | Keep the roles |
| No clear difference, but six sessions find far more than one | Several readers help. The roles are not shown to matter |
| Plain readers find more | Do not use the roles in this form |
| No clear difference, and six find little more than one | Use one reader |
| One plain session finds nearly all | Use one reader for small changes |

It would not show how the roles work on another design or with another model, or which walk helps.

## What needs a model run

Whether the roles find more, how many of their findings are needless, how often they really overlap, whether a role keeps to its limits, and whether somebody who runs a review does lose findings. Nothing here measures any of these.

## Limits

- One evaluator chose the inputs after reading the changes. The false records show what can happen and not how often.
- Gaps and overlaps come from reading the text. Another reader may draw some borders differently.
- A person who reviews the pull request may notice a missing row. We tested the checks and not that person.
- PR 283 also holds legal research. We did not open its sources or judge its rules.
- No design was reviewed with the workflow, and we looked for no faults in Brain's design.

## Repeat it

CLONE is the absolute path of a full clone of Brain, checked out at `157fe04457d9703e3ff44666861792fc8c6f3e9f`. The scripts leave it unchanged. At `c1c56111392bcc5c183886f00eac2d712046e5c4` only part 1 of `law_only.py` runs, because G014 has no plan there yet.

```sh
cd results/2026-12-31-brain-design-roles/tries
python3 -B quotes.py CLONE
python3 -B law_only.py CLONE
python3 -B mutants.py CLONE
python3 -B design_review.py CLONE
python3 -B design_review.py CLONE --tests role
python3 -B new_skill.py CLONE
python3 -B power.py
```

`design_review.py` and `new_skill.py` take about a minute and a half each, and the unit tests several minutes.
