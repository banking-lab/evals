# Evaluation of Brain PR 115

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 115](https://github.com/banking-lab/brain/pull/115), which adds a warning after our [second round](../2026-12-30-second-round/README.md) and answers two findings on [PR 110](../2026-12-30-brain-pr-110-114/README.md)
- **Brain commits:** [`66a332a721e4b53b4e5b47588f590d9d1840b264`](https://github.com/banking-lab/brain/commit/66a332a721e4b53b4e5b47588f590d9d1840b264) (before), [`080784637e1819ad7d87abce181d07c48fb864ef`](https://github.com/banking-lab/brain/commit/080784637e1819ad7d87abce181d07c48fb864ef). The reviewed head `58d5870` has the same files as the merged commit.

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No regression and no reason to revert. The two findings on PR 110 are fixed. The new warning works as described, with two weak spots: any new queue task silences it, also one that asks for no better check, and four notes with review methods do not count as method notes.

| Objective | Result |
|---|---|
| 1. The warning appears only for a recorded weakness without a better check or a task, and never blocks | **Mostly met.** See below |
| 2. A calendar change gives the five rule sets the full notice again | **Met** |
| 3. The main fix of PR 110 cannot be undone without a failing test | **Met**, apart from one variant that Brain named in its request |
| 4. The added wording is clear and claims no more than its evidence | **Met**, with two small remarks |

## 1. The new warning

**It appeared where it should.** We made 29 small changes in a copy and ran the real delivery command on each. A record of a weakness with only a changed research note gave one warning, two such records gave two, and a record in START counted too. The four other kinds of record gave none. A change to the main instructions, a skill, a script, the hosted check or Draft-Review gave none. Every run ended without an error, also with a record that tried to imitate a command to GitHub.

**Brain's counts are right.** We replayed the 113 changes to main up to `0dc220d`. Of these, 27 recorded a weakness, 10 of them changed no check, skill or method note, and the warning would have appeared in 7. In the 9 changes after that, it would have appeared once, for a weakness that the record leaves open on purpose.

**What silences it too easily:**

- **Any new task counts.** The other 3 of the 10 were silent because they added queue tasks. By our reading none of these tasks asks for a better check. In PR 74 (`b548ed4`) and PR 75 (`19f83b0`) they concern other banking questions. In PR 101 (`21df076`) they concern the audit that found the weakness and its corrections, and the improvement itself is only handed on in the record. PR 110 later made it, without a task. A task that is already done silences the warning too.
- **Any edited script counts**, also a test file that has nothing to do with the weakness. Brain says that it cannot see whether an edit fits. In the 17 past changes that did edit a check or instruction, each changed a real script, a skill or the main instructions. We did not judge whether each edit fits its weakness.

**What does not silence it, but could:**

- **Four notes with methods are not on the list:** History-Review, Legal-Interpretation, Book-Review and Message-Audit. The first two call themselves a research method, and the review skill sends its reader to the other two. They also hold findings or status lines. A better question added there still gives the warning. The same holds for the templates and Independent-Judge. This did not cause a false warning on past changes.
- **A changed task.** If the improvement is added to a task that exists already, the warning stays.

## 2. The calendar

Counting Saturday as an open day, changing when a day ends and changing the first words of that paragraph now give the full notice for OPS-09, EXC-04, EXC-05, EXC-07 and EXC-08. MSG-09, EXC-01 and CLR-08 had it already. We edited each of 171 paragraphs in the ten notes that the list names. Only this paragraph changed its result, and no notice was lost.

On the 80 changes to main from the first approval to this one, the notices are the same before and after: 41 full and 57 shorter ones.

## 3. Protection of the PR 110 fix

| Breakage | Result |
|---|---|
| An entry counts for every reader again | Caught |
| Only the first reader counts | Caught |
| Notices with different reasons are joined | Caught |
| The calendar is dropped, for both notes or for one | Caught, 3 of 3 |
| Only the last reader counts | **Passes**. Brain named this gap in its request and plans the test for its next change |

Of 8 breakages of the new warning, 6 were caught. Two pass: only the first of several records is looked at, and a removed queue task also silences it. Both are minor.

## 4. The added wording

**Finding approved rules.** "The log names many of them only as a range such as MSG-01 to MSG-09, so read the notes it links and not only the IDs" is clear and right. At this commit the recorded approvals cover 36 rules, and 18 of them never appear in the log by their own ID.

**A rule that only passed a review.** "Say which of the two the evidence supports" is clear. It does not say what to do when the evidence supports neither. Suggestion: "or that it does not decide".

**The record of the trials** gives our numbers correctly and says that the round could show only a large effect and only for that model. Two remarks:

- It says "60 unseen drafts". They were pairs of drafts, one correct and one faulty: 30 different pairs, each counted in two trials.
- The check "was changed without need" in 2 of 12 trials. That is how our key counts it, but both changes also repaired a general fault that we had missed in our original check. So "without need" is too strong.

Brain does not claim that agents act on the warning, and nothing here shows it.

## Suggestions, most important first

1. Let a new task silence the warning only if the record names the task, for example in its Resume field, and the task is not done.
2. Consider adding History-Review, which is mostly method. The other three cost something: one of the 7 past warnings came with an edit to a status line in Legal-Interpretation, and would have been lost.
3. Add the test for the last reader, as Brain said it will.
4. Correct the two phrases about our trials.

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen, not how often.
- Whether a task belongs to a weakness is our reading of the record and the task.
- The replay used today's checks on older commits. Commits older than the skill added in PR 121 were read without requiring it. The first of the 113 changes has no earlier version to compare. In 14 early ones today's check stops before the warning, because their records are missing or have another form. None of these 15 is among the 10.

## Checks run

Brain's 229 tests, note links and research check pass at `0807846`. Its hosted audit passed there and on the reviewed head.
