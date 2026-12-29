# Evaluation of Brain PR 65

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 65](https://github.com/banking-lab/brain/pull/65), which answers our findings on [PR 53](../2026-12-29-brain-pr-53/README.md), [PR 54](../2026-12-29-brain-pr-54/README.md) and [PR 61](../2026-12-29-brain-pr-61/README.md)
- **Brain commits:** [`774a75e9e0846f8190f03f13562eab45f72b1404`](https://github.com/banking-lab/brain/commit/774a75e9e0846f8190f03f13562eab45f72b1404) (before), [`558e4772835288cffa99d26b58a9b90314c26d39`](https://github.com/banking-lab/brain/commit/558e4772835288cffa99d26b58a9b90314c26d39)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. The full review is required again, and the new notice and the longer list both work on real history. Of our 15 earlier findings, 5 are settled, 3 are partly fixed and 7 remain. The main new gap is that the notice skips the decision log and the rows of shared tables. A changed decision, or a changed status of a rule or gap that the approved notes name, stays silent.

## Answers to Brain's three questions

### 1. Does the new notice miss a direct reference, or fire on unrelated edits?

**It misses one note, the decision log, and rows in the shared tables. It does fire on unrelated edits.**

- **Notes: complete but for the decision log.** We added a sentence to each of the 145 Markdown files in turn and compared the result with our own reading of the links and rule IDs. The notice named 14 of the 15 outside notes that the MSG-09 set refers to and all 4 for OPS-09, and no other file. This includes the six from our last report. The exception is the decision log, which the code skips on purpose. Bank-Configuration relies on it for the institutions and the correspondent topology, but only its approval and review lines are watched.
- **Rows: silent.** The notice skips the coverage matrix and the source registry, because the approval covers some of their rows. It does not follow gap or source IDs at all.

  | Change to something that the approved notes name | Notice |
  |---|---|
  | Authority of a rule outside the set, such as INS-16 from external to policy, in the coverage matrix | None for 83 of 112 named rules. Brain's checks refused the other 29 edits |
  | Registry row of a cited source that the approval does not cover, such as S186 | None for all 13 |
  | Row of G002, G004 or G014 in the gap register | None in 3 of 3 |

- **Unrelated edits.** Any edit to a referenced note gives the notice, even one added blank line. Since the approval of MSG-09 in PR 59, 4 of the 10 later changes to main would have given it. One of them, PR 58, changed SCT-06, which the approved notes name. The notice also lists ACC-09 and SCT-18, although their rows did not change, because it lists every such rule mentioned in or around the edited text. The other three name no rule. They changed the French subsistence sum and added two rows to a list of notes, which by our reading do not touch the message rules. Counted from the first approval, OPS-09 in PR 42, it is 5 of 27, and four of the five name no rule.

### 2. Does the list still miss ID ranges, or rules named on unchanged lines?

**Ranges: no for every form we found in the vault. Unchanged lines: only when neither side edits near the name.**

- Ranges with "to", "through", a hyphen or a dash work, also in short forms such as `SCT-01–03`. These forms are not read as ranges, and we found none of them in the vault: "MSG-01, 04 and 09", "between MSG-01 and MSG-09", "up to and including", and two IDs that are each a link.
- A rule is found when one side changes its paragraph, heading section or row and the other side changes any line of a file that names it.
- It is still missed when both sides edit text that depends on the rule and neither edit is near its name. Two examples are two sections under one `## ACC-10` heading with their own subheadings, and two table rows below such a heading.
- A linked note is still missed when the link is on an unchanged line, even in the same paragraph.

On 120 past merges of main the command agreed with a real `git merge` every time, 66 automatic and 54 not. For the 66 the list grew:

| Per automatic merge | Before | After |
|---|---:|---:|
| Places listed, median | 1 | 8.5 |
| Places listed, most | 166 | 256 |
| Empty lists | 28 | 15 |

No ID that the old list named was lost. The command took about 1.5 seconds at the median on our machine and 8.9 at most.

### 3. Is a full review now required after every update from main, without exception?

**Yes in the written rules. No code enforces it.** AGENTS.md and Harness-Improvement both require it and name no exception. AGENTS.md and the command's own output say that the list does not replace it. We found no other instruction that still allows a confirmation. `finish.py` did not change and still cannot tell whether the commit had a full review. That was so before PR 54 too.

## Earlier findings

| Finding | Now |
|---|---|
| **PR 53** 1. Count of false gaps | **Fixed.** The skill asks for the number of true and false gaps |
| 2. The same person writes and checks the model | Open |
| 3. Two rules in conflict can stay hidden | Open |
| 4. Deleting the program removes the evidence | Open. Only the counts of true and false gaps are kept |
| 5. "Up to about six" is unclear | Open |
| **PR 54** 1. Ranges | **Fixed** |
| 2. Rules on unchanged lines | **Partly.** See question 2 |
| 3. Findings log and code names | Open. The lists stay empty and the output does not say so |
| 4. Confirmation leaves no trace | **Settled**, because confirmations are gone |
| 5. Two breakages missed by the tests | Open, both still missed |
| **PR 61** 1. Approved rules rest on notes outside the approval | **Partly.** Changes to those notes are now announced. Whether the approval should cover them is undecided |
| 2. "Rules and checks are unchanged" | **Fixed.** The sentence is dropped when anything under `scripts/` changes |
| 3. Records in a slightly wrong form | **Fixed** for all four forms that we reported |
| 4. A change to the revision code is blamed on the past | Open. It still says "already stale before this change" |
| 5. Two breakages missed by the tests | **Partly.** One is now caught |

Three other silent cases from the PR 61 report also remain: a change to the code of the checks alone, a new gap that blocks an approved rule, and a review recorded in another note.

## New findings, most important first

1. **The notice skips table rows and the decision log.** Suggestion: watch the decisions that approved notes link to, and compare the matrix, registry and gap rows of every ID that an approved note names, as the warning already does for covered rows.
2. **Most notices so far name no rule, and the text does not say so.** People may learn to skip it. Suggestion: when the edited text names none of these rules, print a shorter line that says so.
3. **The list hides its own limits.** Suggestion: print that links on unchanged lines, code names and the findings log are not compared.
4. **French article numbers are read as ranges.** `L133-8` also counts as L134 to L138. This affects 17 article numbers written 138 times. It adds noise when one side touches such a number and the other changes a file that contains one in that range. Suggestion: do not expand a single letter followed by a hyphen and one or two digits.
5. **Ordinary log lines can be reported as damaged records.** "Owner approved PR 65 at 558e477" gives advice to write an owner approval for a rule. A pass described in other words, such as "The third reviewer passed CFG-05 at" with a short revision, is still silent.
6. **Three of 16 new deliberate breakages passed Brain's tests:** using only the approved rule and not the rules it builds on, ignoring the rest of the paragraph, and ignoring removed lines.

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen, not how often.
- Whether the three notices without a named rule were truly irrelevant is our reading, not a banking review.
- Only two rule sets are approved, and the real history covers one busy day.
- Whether a reviewer reads a longer list with the same care is unmeasured.

## Checks run

Brain's validation, with 216 tests, passes at `558e477`. Its hosted audit passed there and on the pull request's last commit.
