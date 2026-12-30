# Evaluation of Brain PR 77

- **Date:** 2026-12-30. **Model run:** none. The two skill questions are reviewed here and get a proposed trial, not a result.
- **Pull request:** [brain PR 77](https://github.com/banking-lab/brain/pull/77), which answers our findings on [PR 65](../2026-12-29-brain-pr-65/README.md) and earlier ones
- **Brain commits:** [`b079c3c307ea960aba5be4a8a5e511e1e12df2c9`](https://github.com/banking-lab/brain/commit/b079c3c307ea960aba5be4a8a5e511e1e12df2c9) (before), [`eed005bc3918f0c168743e57dc4548d7e31420a6`](https://github.com/banking-lab/brain/commit/eed005bc3918f0c168743e57dc4548d7e31420a6)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. The rows and decisions that were silent in our PR 65 probes are now announced. We found one consequence that Brain does not name, and it should be fixed first: a change to the common rules that four of the seven approved message notes send their reader to now gets only the "Lower priority" line, which says that no used rule is named.

## 1. The notice on decisions and table rows

### What it announces and what it misses

| Change | Should be announced | Announced |
|---|---:|---:|
| Any cell of a matrix row, or the row removed | 112 rows | 112 |
| Document, state or scope words of a source row, or the row removed | 14 rows | 14 |
| Any cell of a gap row, or the row removed | 3 rows | 3 |
| Each part of the decision log, one sentence added | 16 parts | 16 |
| New gap that names an approved rule | 1 | 1 |

No row outside this set was named, among 219 matrix, 450 source and 8 gap rows. This confirms Brain's count of 129 rows. The table is for the message rules. OPS-09 names one of these source rows, S210, and it was announced. Adding a sentence to each other Markdown file still gives a line for all 14 and 4 outside notes and no other file.

**These remain silent:**

- **A new decision in the same entry as a review or approval line.** Brain's documentation says so and asks authors to keep them apart. Nothing checks it.
- **Another note link in the scope cell of a source row**, for all 14 rows. Brain names this one.
- **Signs in the scope cell**, such as a comma changed to `<`. Only words are compared. We found no such sign in the 14 rows.
- **K001**, a setting that Bank-Configuration names. Its row is in Simulation-Review, a note that is not linked and not one of the three tables.
- A new checking date or interval, on purpose.

### False alarms

We replayed the 42 changes to main after the first approval, up to and including this one. "Due" means that a rule, source, gap or decision used by the approved notes changed. That is our reading, not a banking review.

| | Before | After |
|---|---:|---:|
| Changes with a full notice | 10 | 6 |
| Of these, due by our reading | at least 3 | at least 3 |
| Changes with only the shorter line | none | 6 |

- **Due:** PR 58 changed SCT-06. PR 73 defined when ACC-09 applies. PR 75 said that SCT-06 does not apply in Morocco to money kept under a restriction. PR 68 edits the same part of Account-Lifecycle, and we could not tell whether it matters for the message rules.
- **False: 2 of 6, both new and both from the decision log.** PR 59 recorded the approval itself and adjusted the text of the review entry. PR 74 recorded choices for the exception rules.
- **Any change to the wording of an entry in the decision log, and any new entry without a review or approval line, now gives a full notice for the message rules**, even for the entry on the MIT License. By our reading Bank-Configuration relies on 4 of the 16 parts: the three on banks and topology and the one on unresolved usage. Suggestion: link the entry that is meant, and give the full notice for that entry and the shorter line for others.

## 2. Are the three named regressions the only ones?

In its request Brain named three: another note link in a source row is silent, a pull request line that names a rule in lower case no longer warns, and a sentence about a passed check can give a needless notice. They are as described.

**They are not the only ones. The first one below matters.**

1. **The common rules lost their full notice.** Brain documents that an edit which names no used ID gets the shorter line, but not what this does here. Four approved notes point to Business-Specifications for shared rules. Message-Contracts says "Apply the shared evidence and failure rules in Business-Specifications". That section holds five numbered rules without IDs. One of them says that missing evidence makes a check inconclusive. We added "Never do this." to each of the five. Before, all five gave the full notice. Now all five give "Lower priority: … the edited text names no rule, source or gap that they use", even when a rule is deleted.
   - More broadly, in a sample of 400 lines from the 14 outside notes, 269 now give only the shorter line. At least some are operative rules, such as "Apply Message-Contracts validation before any transition" in Instant-Transfers.
   - Suggestion: give these five rules IDs, or always give the full notice for that section. Also let the shorter line say "names no rule by its ID", since the present text suggests that nothing relevant changed.
2. **Spelling variants of a pull request line.** "Independent review passed pull-request 77 at 51b49cd" and "Owner approved PR 01" with a short revision, a possible slip for PRF-01, no longer warn. This is the same kind as the lower-case case that Brain names, and equally small.

3. **An old stale approval is no longer called old when the change touches any file under `scripts/`.** The text then names both possible causes. That is the price of the fix for the PR 61 finding, and we think it is worth it.

The list for updates did not get worse. On 147 past merges it agreed with a real `git merge` every time, 76 automatic and 71 not. The only IDs that it no longer lists are false ones from French article numbers.

## 3. Earlier findings

| Finding | Now |
|---|---|
| **PR 65** 1. Rows and decision log | **Fixed**, apart from the silent cases above |
| 2. Notices that name no rule | **Fixed** by the shorter line, which caused the regression above |
| 3. The list hides its limits | **Fixed** |
| 4. French article numbers | **Fixed** |
| 5. Ordinary log lines reported as damaged | **Fixed.** A short revision in a list item is now reported too, but not in a plain sentence |
| 6. Three missed breakages | **Partly.** One is caught. Ignoring the rest of the paragraph and ignoring removed lines are still missed |
| **PR 53** 2 to 5. Wording of the throwaway model step | **Addressed** in the text, all four. The effect is untested |
| **PR 54** 2. Rules on unchanged lines | Partly, as before |
| 3. Findings log and code names | **Settled.** The output now says what is not compared |
| 5. Two missed breakages | **Settled.** One is caught. We agree with Brain that the other changes no result |
| **PR 61** 1. Rules outside the approval | Partly. Announced, but whether the approval should cover them is for the owner |
| 4. Revision code blamed on the past | **Fixed** when the changed script is part of the compared change. A local change that is not committed is still blamed on the past |
| 5. Missed breakage | Partly. Hiding the warning when earlier files cannot be read is still missed |

Of the 15 findings on PRs 53, 54 and 61, 12 are now settled and 3 partly. All 16 new breakages that we tried on this change were caught.

A change to the check code alone, and a review recorded in another note, stay silent. Brain gives reasons for both, and we accept them.

## 4. Naming every public case in the reviewer's scope

**Reasonable to keep, not shown to work beyond one case.** Brain says so itself.

- **One case, chosen afterwards.** 4 of 4 readings against 0 of 2 come from one known error, with 1 of 2 for a sentence that only asks to work out every case again, and the winning wording was seen in the results. Chance alone would give a split as clear as 4 of 4 against 0 of 2 in about 1 of 15 such tests.
- **Two things changed at once.** The readers got the list of cases and the question which of them contradict the rules. The test cannot say which one helped.
- **The wrong case was added by the change itself.** So the test says nothing about the main promise of the text, "including cases that the change does not mention".
- **The scope can be large.** ACC-18, the rule in that test, stands in the Rules column of 72 public cases today. The skill does not say what to do when a reviewer cannot work out all of them. It does ask how many were worked out, which makes this visible. Suggestion: split them between reviewers.
- **It instructs the one who writes the brief, not the reviewer.** Whether an agent that reads the skill writes such a brief is a separate question that Brain's test and the trial below leave open.

## 5. The step for opposing rules

**Leaving it out was right on this evidence.** 5 of 6 against 3 of 6, with one more in part, is well within chance, and the whole gain came from one round. False alarms were hardly checked. Two readers did not report the solved conflict again.

## 6. Proposed trial

**We propose 40 runs with one model. It answers both new questions and the PR 53 question.** No run is authorized.

| Trial | Runs |
|---|---:|
| Naming the cases, against the change only and against a second reader | 24 |
| The same plus the step for opposing rules | 32 |
| **The same plus the throwaway model from PR 53** | **40** |
| The same plus a list without a program | 48 |

Separate trials for the three questions would need 56 runs.

| Part | Plan |
|---|---|
| Items | 8 new invented rule sets, each with a change to a rule on amounts and about ten public cases. 6 are defective, 2 are sound. None uses Brain's notes or its known defects |
| Defects in each defective item | One wrong amount in a case, one pair of express rules that conflict and one other event-order defect. In 3 items the change adds the wrong case, in 3 it is an old case that the change does not mention. The conflict and the event-order defect lie inside the changed text, so that a brief on the change alone does not hide them |
| Traps in every item | A pair of rules that looks opposed but is settled by a general sentence |
| Base arm | Brain at `eed005b` without the paragraphs under test. The brief names the change only. Two independent runs per item |
| Cases arm | The base brief plus the list of cases and the question. One run per item |
| Opposing rules arm | The base plus that step. One run per item |
| Program arm | The base plus the present throwaway model paragraph. One run per item |

**Why sharing is sound**

- The two base runs together are the "second independent reader", so that comparison costs no extra arm. Fix in advance which base run counts as the single reader.
- All arms start from one Brain commit and differ in one step only. This replaces the two commits in our PR 53 proposal, because the paragraph has been reworded since and all arms need one common base. The PR 53 question then concerns the present wording.
- The items keep the 12 event-order defects of the PR 53 plan. The conflicts are 6 of them, and the wrong case takes the place of its "other defect".
- The arms share the same base runs, so an unlucky base run affects every comparison. Report each comparison separately and never add them up.

**Measures**

- **Main:** wrong amounts found out of 6, cases arm against the single base reader. The same against both base readers together comes second.
- **Others:** opposing pairs found out of 6 for the opposing rules arm and event-order defects out of 12 for the program arm, each against the same single base reader.
- **False alarms:** on the traps, the correct cases and the 2 sound items. Two graders judge without knowing the arm.
- **Cost:** time and tokens per run. A second reader costs a whole run, so report defects found per run too.
- **Use of the step:** whether the reader worked out the cases, traced both rules or ran a program.

**What it could show**

- If one arm finds the defect in all 6 defective items and the base in none, chance is an unlikely reason (two-sided sign test, p = 0.03). One tie already makes it a signal only.
- That limit holds for one comparison named in advance. To support a claim on all four at once, 8 defective items are needed, so 50 runs with the 2 sound ones.
- Even a step that truly helps on 9 of 10 items would win all 6 only about half the time. So a mixed result would not show that a step is useless.

**What it could not show**

- That naming the cases is as good as a second reader. A similar score on 6 items proves no equality.
- The effect inside the skill as it stands, or how the steps work together. The base lacks both paragraphs, and each arm adds one.
- Whether the program itself helps with conflicts. Its paragraph also asks to list every rule for each event, much like the step for opposing rules.
- The check by a second person that the program paragraph asks for. With one reader per run, that reader can only report that nobody did it.
- Whether the list of cases or the question helps. That needs one more arm, 8 runs.
- Whether agents write such a brief on their own, how the step works with 72 cases, or how other models behave. A second model doubles the runs.
- A difference between wrong cases that are new and old, with 3 items each.

**Before a first run** it needs the owner's approval of model and usage, protected items with a separately checked key, a grader for reported defects, rules fixed in advance and a rehearsal of the base arm on three public practice items, 3 runs more. If the base finds all three wrong cases, the items are too easy and need to be harder before the trial starts.

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen, not how often.
- Which notices were due is our reading. Only two rule sets are approved.
- The comments on the two skill steps rest on Brain's record. We did not see the outputs of its readers.

## Checks run

Brain's validation, with 222 tests, passes at `eed005b`. Its hosted audit passed there and on the pull request's last commit.
