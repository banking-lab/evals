# Evaluation of Brain PRs 110 and 114

- **Date:** 2026-12-30. **Model run:** none.
- **Pull requests:** [brain PR 114](https://github.com/banking-lab/brain/pull/114), which lets a rule have public cases in several notes, and [brain PR 110](https://github.com/banking-lab/brain/pull/110), which answers our findings on [PR 92](../2026-12-30-brain-pr-92/README.md) and adds a review question
- **Brain commits:** [`2d1dacdd0e06cabe981ca4d6fa2dcd5cf9ec6fe2`](https://github.com/banking-lab/brain/commit/2d1dacdd0e06cabe981ca4d6fa2dcd5cf9ec6fe2) (before), [`d8ba619e5ac30550101bba9909b09f3ddecca7e9`](https://github.com/banking-lab/brain/commit/d8ba619e5ac30550101bba9909b09f3ddecca7e9) (PR 114), [`0dc220df658bc6a53be22c4375873d30c53948ff`](https://github.com/banking-lab/brain/commit/0dc220df658bc6a53be22c4375873d30c53948ff) (PR 110)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert either change. Both do what they claim, apart from one needed notice that PR 110 makes shorter, see finding 2. The most useful follow-up is a test: the main fix of PR 110 can be undone without a failing test.

"Approved rule sets" below means the seven with a recorded review and approval: MSG-09, OPS-09, EXC-01, EXC-04, EXC-05, EXC-07 and EXC-08.

## PR 114: cases in several notes

| Objective | Result |
|---|---|
| Cases are found in several notes, a missing case is still reported | **Met.** A case in a note that the index does not name is refused. So are a missing note, a note that never mentions the rule, a repeated note and eleven other wrong forms of the cell. A rule with a dash and no case is still reported |
| A case in a new note leaves other approvals valid | **Met.** We gave each of the 314 rules a second note with one case, one rule at a time. Only the approved rule sets that build on that rule became stale. For 287 rules that was none. The same new case for CLR-01 in its present note, Ordinary-Cases, undoes EXC-01 and MSG-09 |
| A changed or removed case makes its approval stale | **Met in all our edits that change words, order or index.** We changed, deleted, reordered and moved cases in both notes for five rules. Each accepted edit made every approval that covers the note stale, and the warning named the cause. No approval covers the second note of CLR-01, so four of the five rules test this. Finding 3 describes the one exception, which moves text without changing a word |

The revisions of all 314 rules are the same before and after the change, as Brain says. The readers of a second note also work for the notices, the challenge inputs and the checks of open boundaries and simulations.

## PR 110: listed passages, notices and the review question

| Objective | Result |
|---|---|
| A listed passage counts only for the note that sends readers there, and no needed notice is lost | **Mostly met.** We edited each of 165 paragraphs in the ten notes that the list names. For 11, all in Ordinary-Transfers, OPS-09, EXC-04, EXC-05, EXC-07 and EXC-08 no longer get the full notice. They still get the shorter line. The only text without an ID that their notes need from it is the deadline B. The paragraph that defines B still gives the full notice, but the one with its calendar does not, see finding 2 |
| Removing one entry fails a test, and a new instruction without an entry is found | **First part met** for all 22 entries, and for the emptied list. **Second part met for the words that Brain lists.** See finding 4 |
| Full notices fall from 38 to 21 in the same 14 of 66 changes | **Confirmed.** Naming the reader removes 6, exactly the 6 that we called needless. Combining equal notices removes 11 more and loses no rule set |
| Bank-Adapter-Contract is listed for Message-Trials | **Met.** Any edit there gives the full notice for MSG-09 and EXC-01 |
| Lower-case CFG and PRF rules warn in a pull request line | **Met.** We found no new false warning, for example on "dec-29", "sha-256" or "pr-66" |
| The review question is clear and its claim is supported | **Mostly.** See below |

### The review question

We judged it by reading only.

**The instruction is clear about what to compare and what to report.** Two places leave the reader to guess:

- **Which rules count as approved.** It sends the reader to the decision log. The lines there name 7 rules, and those approvals cover 27. The log's prose adds ranges, such as "MSG-01 to MSG-09", and names CFG-05, but 13 of the 27 never appear there by their own ID. A reader who searches by ID can miss them.
- **What happens on a clash with a rule that only passed a review.** The last sentence covers approved rules only.

**The record claims no more than the test showed.** It says that both readers with the question found the CFG-05 clash, that neither of the two without it did, that all four missed another clash, and that the sample is small. Read it as a promising example and not as proof of an effect:

- With two readers on each side, chance alone would give this split in 1 of 6 random assignments if exactly two readers were going to find the clash.
- The question was written after this very clash was missed, and tested on the same drafts. It has not been tried on a clash that its author did not know.
- The record says that each reader with the question named more differences. It does not say how many of them were right, so false alarms are unknown.
- It does not name the model or say whether the readers' results were judged without knowing who had the question.
- The words on rules that only passed a review were added afterwards, which the record says.

Keeping the question is reasonable, because it is cheap and its limits are stated.

## Findings, most important first

1. **PR 110: the main fix is not tested.** We let each entry count for every rule set again, which is the fault from PR 92. All of Brain's tests passed. Letting only the first note count, or joining notices with different reasons into one, also passed. Suggestion: one test in which two notes link to the same text, only one is listed, and only its rules get the full notice.
2. **PR 110: a change to the calendar behind B gives four of the exception rule sets and OPS-09 only the shorter line.** Ordinary-Transfers defines B through "the following open day". Which days are open, and when a day ends, stands in another paragraph, "Use a unique posting role". Counting Saturday as an open day there moves B. MSG-09 and EXC-01 still get the full notice, OPS-09, EXC-04, EXC-05, EXC-07 and EXC-08 lost it. The effect is small, because Operational-Evidence uses B as an example. Suggestion: list that paragraph for Operational-Evidence and Ordinary-Cases, as is already done for Bank-Configuration.
3. **PR 114: text can move between two notes without making the approval stale.** The revision joins the texts of a rule without marking where one note ends. If the end of one note moves to the start of the next, the joined text can stay equal.
   - This is older than PR 114. At `d8ba619` we moved the opening of Exception-Basics-Cases, up to and including the header row of its case table, to the end of Payment-Exception-Basics. All seven approvals stayed valid and no warning came, although no case under that header counted any more. The readiness check did report the cases as missing.
   - PR 114 adds one more such boundary, between two case notes. We moved a case row across it for EXC-04. EXC-04 stayed approved, while four other approvals became stale because they also use the first note on its own.
   - No word can change this way, and it needs an exact cut, so an accident is unlikely. Suggestion: include the file name and length of each text in the revision. That changes every revision, so do it together with the next planned approval.
4. **PR 110: the instruction test knows only some wording.** It found 8 of 19 sentences that we wrote. It missed "Take the deadline from", "Handle it as in", "according to" and "Applying", among others. It also passes when a note that is already listed gains an instruction about another part. Brain documents both limits. "Applying" is an easy addition, since "Using" is there.
5. **PR 114: five readers of a second note are not tested.** Reading only the first note in the notices, the list of links, the challenge inputs, the open boundaries or the simulation check passes all of Brain's tests. The code is right today.
6. **PR 114: a new case note still causes a needless notice.** It changes the last cell of the rule's index row. For 112 of the 287 rules outside the approved sets, that alone gives a full notice, although the rule itself is unchanged. The clearing rules are among them. Suggestion: ignore that cell in the notice, as is already done for the checking date of a source.
7. **PR 114: a mention is enough for a second note.** The pull request says that each named note must hold a case of the rule. A sentence such as "CLR-01 is not tested here" is accepted too. That was already so for one note, and missing kinds of case are counted separately, so this is minor.

Of 20 deliberate breakages, 12 were caught and 8 passed. The 8 are the three of finding 1 and the five of finding 5.

## Findings on PR 92

| Finding | Now |
|---|---|
| A listed note counts for every rule set that links to it | **Fixed**, but the fix is not tested |
| The list is not tested | **Fixed** |
| Bank-Adapter-Contract may be missing | **Fixed**. The new test also found "Unmatched money" in Message-Contracts |
| Lower-case CFG and PRF rules stay silent | **Fixed** |

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen, not how often.
- Which notices are needed is our reading of the text, not a banking review.
- The replayed history covers two days.
- The review question was not tested. We did not see the outputs of Brain's four readers.

## Checks run

Brain's tests pass at `d8ba619` (225) and `0dc220d` (227), as do its note links and research check. Its hosted audit passed on both commits and both reviewed heads.
