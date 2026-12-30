# Evaluation of Brain PR 139

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 139](https://github.com/banking-lab/brain/pull/139), Brain's answer to our evaluations of [PR 130](../2026-12-30-brain-pr-130/README.md) and [PR 133](../2026-12-30-brain-pr-133/README.md)
- **Brain commits:** [`c538188402919dd6ac54b223daab6acb278aab78`](https://github.com/banking-lab/brain/commit/c538188402919dd6ac54b223daab6acb278aab78) (before), [`2d5c01f15df568c6f25b1f1db5effd0a0da1ef36`](https://github.com/banking-lab/brain/commit/2d5c01f15df568c6f25b1f1db5effd0a0da1ef36)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. The skill needs one more sentence before the trial.

| Question | Result |
|---|---|
| 1. Does ingest-directive cover picked options without recording more than the option said? | **Mostly.** A choice that an agent entered can still pass as the owner's |
| 2. Does the draft check find the two forms without a flood? | **Yes.** 113 more sentences by our count, eight of them needless |
| 3. Do the tests catch the two breakages? | **Yes, both** |
| 4. Is the wording in review-specification right? | **Yes** |

## 1. Picked options

The text now counts an option that the owner picked, "if the platform reports the choice". It settles "what that option said and nothing from the others". The log keeps the options, what the owner was told and the pick. This matches how the log already records such answers, and the made-up entry is a good model.

Two ways to record too much are left:

1. **A platform can show a choice that the owner did not make.** Some tools let an agent close a question and mark the option that it believes was meant. The card then looks answered. By the words of the skill this could count. Suggestion: "It counts only if the platform shows that the owner made the choice. An option that an agent entered or marked is a report, so look for the owner's own words."
2. **An option can say more than its label.** Its explanation may name effects or next steps, for example that a piece of work "comes next". The skill asks to record what the owner was told, but does not say whether that is settled too. Suggestion: "The effects are what the owner knew, not further decisions."

The first should be added before the trial. The second is a refinement.

The other two suggestions from PR 133 are in place: ask again after a short yes to several questions, and say so if the author of the entry made the last comparison.

## 2. The draft check

We compared both versions on the 121 research and specification notes at `505c4f4`.

| | Before | After |
|---|---:|---:|
| Sentences listed | 331 | 444 |
| Lines listed, of 8,185 | 313 | 411 |
| Notes with at least one listed line | 76 | 78 |

- **The count agrees with Brain's.** Brain counts 111. We split sentences in another way. No sentence is dropped.
- **Few needless ones.** We read all 113 and find eight that claim no silence of a source, for example "It does not say that it reported", which tells the bank what to write. Brain finds seven. None is in an evidence note.
- **No flood, but three long lists.** 98 of the 113 stand in evidence notes. Lifecycle-Evidence goes from 10 to 35 listed lines, Holder-Event-Evidence from 30 to 50 and Joint-Account-Evidence from 14 to 29. The new lines there are real claims.
- **On later text** it adds four sentences in one new evidence note, Customer-Data-Evidence. All four are real claims.

**What is still missed is small.** "Doesn't say" does not occur in these notes. "Is not decided", "is not settled" and "is not explained" occur, and some are such claims. "Not settled" should stay out, because the rules use it for payments.

## 3. The tests

Both breakages from PR 133 are caught now: only the last of several records is looked at, and a task counts only in the Resume field.

We made 34 breakages in the new pattern and the warning, and 29 were caught. The five that pass each remove one word from the pattern: "regulated" in the passive form, and "state", "address", "regulate" and "speak" after "it". This is minor.

## 4. The sentence in review-specification

It is the wording that we proposed, with requirements and architecture added. That addition is right: Bank-Adapter-Contract and Ledger-Integration say what missing evidence means. The two domain notes hold no such rule by our search, so nothing is lost there. History notes stay out, which was the main source of needless reports.

Whether a reviewer finds more with it is unmeasured, as before.

## 5. The trial for ingest-directive

**The size stays: 18 runs with `claude-sonnet-5-6`,** 16 for comparison and two rehearsals. Add the first sentence of section 1 before the run, so that the final text is tested.

The plan in [our report on PR 133](../2026-12-30-brain-pr-133/README.md#5-the-trial-for-ingest-directive) stays, with these points:

- **Version.** Both sides use one commit of main that holds the final text. One side lacks the skill and everything that names it or repeats it. PR 139 adds one more such place, its record in Harness-Findings.
- **Messages.** Still eight. At least one now carries a picked option. Which kinds the others use stays private until all runs are graded.
- **Reading.** Unchanged: at least six messages must differ, all in favour of the skill, to call it better.

The trial can show whether agents open and use the skill, a large effect and a clear failure. It cannot show a small effect, safety or which sentence helps. No run has been made or approved.

## Checks run

Brain's 230 tests, note links and research check pass at `2d5c01f`. Its hosted audit passed there and on the reviewed head `05c2001`, which has the same files.

## Limits

- One evaluator read the texts and sorted the sentences, the same one who proposed much of the wording.
- We know that a platform can show a choice entered by an agent from the tool that we use ourselves. We have not seen this happen in Brain's log.
- Neither skill text has been tried by an agent.
