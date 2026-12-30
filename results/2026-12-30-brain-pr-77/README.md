# Evaluation of Brain PR 77

- **Date:** 2026-12-30. **Model run:** none. The two skill questions are reviewed here and get a proposed trial, not a result.
- **Pull request:** [brain PR 77](https://github.com/banking-lab/brain/pull/77), which answers our findings on [PR 65](../2026-12-29-brain-pr-65/README.md) and earlier ones
- **Brain commits:** [`b079c3c307ea960aba5be4a8a5e511e1e12df2c9`](https://github.com/banking-lab/brain/commit/b079c3c307ea960aba5be4a8a5e511e1e12df2c9) (before), [`eed005bc3918f0c168743e57dc4548d7e31420a6`](https://github.com/banking-lab/brain/commit/eed005bc3918f0c168743e57dc4548d7e31420a6)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. The rows and decisions that were silent in our PR 65 probes are now announced. We found one regression that Brain does not name, and it should be fixed first: a change to the common rules that every approved message note tells its reader to apply now gets only the "Lower priority" line, which says that no used rule is named.

## 1. The notice on decisions and table rows

### Changes it still misses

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
| Of these, due by our reading | 1 | 1 |
| Changes with only the shorter line | none | 6 |

- The one that was due is PR 58, which changed SCT-06.
- Three of the other five (PRs 68, 73 and 75) edit attachment rules in Account-Lifecycle in paragraphs that only mention SCT-06, SCT-12 or ACC-09.
- **Two are new, and both come from the decision log.** PR 59 recorded the approval itself and adjusted the text of the review entry. PR 74 recorded choices for the exception rules.
- **Any edit to the decision log now gives a full notice for the message rules**, even in the entry on the MIT License. By our reading Bank-Configuration relies on 4 of the 16 parts: the three on banks and topology and the one on unresolved usage. Suggestion: link the entry that is meant, and give the full notice for that entry and the shorter line for others.

## 2. Are the three named regressions the only ones?

**No. The first one below matters.**

1. **The common rules lost their full notice.** Four approved notes point to Business-Specifications for shared rules. Message-Contracts says "Apply the shared evidence and failure rules in Business-Specifications". That section holds five numbered rules without IDs. One of them says that missing evidence makes a check inconclusive. We added "Never do this." to each of the five. Before, all five gave the full notice. Now all five give "Lower priority: … the edited text names no rule, source or gap that they use".
   - More broadly, in a sample of 400 lines from the 14 outside notes, 269 now give only the shorter line. At least some are operative rules, such as "Apply Message-Contracts validation before any transition" in Instant-Transfers.
   - Suggestion: give these five rules IDs, or always give the full notice for that section. Also let the shorter line say "names no rule by its ID", since the present text suggests that nothing relevant changed.
2. **Spelling variants of a pull request line.** "Independent review passed pull-request 77 at 51b49cd" and "Owner approved PR 01" with a short revision, a possible slip for PRF-01, no longer warn. This is the same kind as the lower-case case that Brain names, and equally small.

The other two limits that Brain names are as described. "MSG-09 did not pass at 558e477" gives a needless notice too.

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
| 4. Revision code blamed on the past | **Fixed.** When scripts change, the text leaves both causes open |
| 5. Missed breakage | Partly. Hiding the warning when earlier files cannot be read is still missed |

Of the 15 findings on PRs 53, 54 and 61, 12 are now settled and 3 partly. All 16 new breakages that we tried on this change were caught.

A change to the check code alone, and a review recorded in another note, stay silent. Brain gives reasons for both, and we accept them.

## 4. Naming every public case in the reviewer's scope

**Reasonable to keep, not shown to work beyond one case.** Brain says so itself.

- **One case, chosen afterwards.** 4 of 4 readings against 0 of 2 come from one known error, and the winning wording was seen in the results. Chance alone would give a split this clear in about 1 of 15 such tests.
- **Two things changed at once.** The readers got the list of cases and the question which of them contradict the rules. The test cannot say which one helped.
- **The wrong case was added by the change itself.** So the test says nothing about the main promise of the text, "including cases that the change does not mention".
- **The scope can be large.** ACC-18, the rule in that test, is named in 71 public cases today, and the median rule in 1. The skill does not say what to do when a reviewer cannot work out all of them. It does ask how many were worked out, which makes this visible. Suggestion: split them between reviewers.
- **It instructs the one who writes the brief, not the reviewer.** Whether an agent that reads the skill writes such a brief is a separate question that Brain's test and the trial below leave open.

## 5. The step for opposing rules

**Leaving it out was right on this evidence.** 5 of 6 against 3 of 6, with one more in part, is well within chance, and the whole gain came from one round. False alarms were not compared.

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
| Defects in each defective item | One wrong amount in a case, one pair of express rules that conflict and one other event-order defect. In 3 items the change adds the wrong case, in 3 it is an old case that the change does not mention |
| Traps in every item | A pair of rules that looks opposed but is settled by a general sentence |
| Base arm | Brain at `eed005b` without the paragraphs under test. The brief names the change only. Two independent runs per item |
| Cases arm | The base brief plus the list of cases and the question. One run per item |
| Opposing rules arm | The base plus that step. One run per item |
| Program arm | The base plus the present throwaway model paragraph. One run per item |

**Why sharing is sound**

- The two base runs together are the "second independent reader", so that comparison costs no extra arm. Fix in advance which base run counts as the single reader.
- All arms start from one Brain commit and differ in one step only. This replaces the two commits in our PR 53 proposal, which now differ in too much else. The PR 53 question then concerns the present wording.
- The items keep the 12 event-order defects of the PR 53 plan. The conflicts are 6 of them, and the wrong case takes the place of its "other defect".
- The arms share the same base runs, so an unlucky base run affects every comparison. Report each comparison separately and never add them up.

**Measures**

- **Main:** wrong amounts found out of 6, cases arm against the single base reader. The same against both base readers together comes second.
- **Others:** opposing pairs found out of 6, event-order defects out of 12, each for its own arm.
- **False alarms:** on the traps, the correct cases and the 2 sound items. Two graders judge without knowing the arm.
- **Cost:** time and tokens per run. A second reader costs a whole run, so report defects found per run too.
- **Use of the step:** whether the reader worked out the cases, traced both rules or ran a program.

**What it could show**

- If one arm finds the defect in all 6 defective items and the base in none, chance is an unlikely reason (two-sided sign test, p = 0.03). One tie already makes it a signal only.
- That limit holds for one comparison named in advance. To support a claim on all four at once, 8 defective items are needed, so 50 runs with the 2 sound ones.

**What it could not show**

- That naming the cases is as good as a second reader. A similar score on 6 items proves no equality.
- Whether the list of cases or the question helps. That needs one more arm, 8 runs.
- Whether agents write such a brief on their own, how the step works with 71 cases, or how other models behave. A second model doubles the runs.
- A difference between wrong cases that are new and old, with 3 items each.

**Before a first run** it needs the owner's approval of model and usage, protected items with a separately checked key, a grader for reported defects, rules fixed in advance and one rehearsal on a public practice item. If the base readers find most wrong cases in the rehearsal, the items are too easy and the trial would show nothing.

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen, not how often.
- Which notices were due is our reading. Only two rule sets are approved.
- The comments on the two skill steps rest on Brain's record. We did not see the outputs of its readers.

## Checks run

Brain's validation, with 222 tests, passes at `eed005b`. Its hosted audit passed there and on the pull request's last commit.
