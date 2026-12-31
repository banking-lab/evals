# Trials of draft reviews

Status: one trial has run. It [stopped after 6 of 30 runs](../results/2026-12-31-review-specification-trial/README.md), because Sonnet found all 12 contradictions without the skill.

These trials ask whether a Brain skill helps an agent to find contradictions between a new draft and rules that Brain has already approved. Each draft holds planted contradictions, clauses that look odd and are right, and plain ones. [Evaluation methodology](Evaluation-Methodology.md#make-a-case-hard-but-fair) explains why.

## Run it

| Command | Expected result |
|---|---|
| `python3 scripts/test_findings.py` | Challenges the grader with lists of guesses, repeats, broken answers, leaked keys and unfair keys. `make challenge` runs it too. |
| `python3 benchmarks/review-practice/without.py ../brain a7d187a09de539e05ca3ae069caaddd373f5af24` | Builds the Brain commit without the skill, `c464d0b66d49ebbf87e109e5d5df7e9cccadfdad`. It adds loose Git objects to that clone and changes no branch or file. Run it before the next two commands. |
| `python3 frameworks/trials/findings.py check PLAN KEY ../brain` | Names each reason why a key is unfair, and how far a word search is from each answer. |
| `python3 frameworks/trials/runner.py benchmarks/review-practice/plan.json` | Two scripted reviewers without understanding review the [practice draft](../benchmarks/review-practice/inputs/n1.md). Needs local Docker. |
| `python3 frameworks/trials/findings.py grade RUN_FOLDER KEY` | Counts what each arm found and compares the arms draft by draft. |

## Grade a run

The agent writes at most ten findings. Each names a clause, the rule that it contradicts and what goes wrong.

- *Program.* A finding counts as planted if it names a planted clause and only rules that the key accepts. A planted clause with another rule is unclear. An odd clause that is reported is a false alarm.
- *Readers.* `--sheet NEW_FOLDER` writes all findings in random order without trial or arm, and a map back to them. Two readers mark each one as planted, other (a true fault outside the key) or needless. Put the agreed marks into a file by trial finding, such as `{"t001-1": "planted"}`, and pass it with `--readings`. They decide in place of the program.
- *One arm.* For step 1 the command prints the counts, then says that the comparison is withheld and ends with an error. That is expected.
- *Comparison.* The unit is the draft. The exact chance comes from giving each draft's difference either sign. One side is better only at 5% or less, so at least six drafts must differ.

A finding can still reveal its side in its words. The sheet does not remove mentions of a skill, so replace them before you give it to a reader.

## Next trial: mistakes that real reviews missed

A plan of 31 December 2026. No case is written, nothing has run and no run is approved. It again tests `review-specification` with `claude-sonnet-5-6`.

**Idea.** Brain keeps every earlier version of its notes. Several notes passed an independent review, and a later audit still found faults in them. We give the agent the vault as it stood just before the correction and ask it to review one of those notes. The faults are real, the notes are up to 64 KB long, and nobody wrote them for a test.

**Why not one planted mistake in a long change.** It gives one yes or no for each case. Even 24 such cases, 48 runs, would show a rise from 30% to 60% found less than half the time. We would also write the mistakes ourselves again, and those were too easy. Keep it as the fallback if too few real faults qualify.

### Where the cases come from

| Audit in Brain | Vault before the correction | Rows |
|---|---|---:|
| [Fourth audit, daily service](https://github.com/banking-lab/brain/pull/111) | `d054b7763980d467e8e2238364921d241f43da79` | 16 |
| [Fifth audit](https://github.com/banking-lab/brain/pull/129) | `8164d70611811e34aadb7cd7e2eefc95245eafdf` | 25 |

The 41 rows name about 15 notes. Many rows are gaps, where no rule spoke about a situation. A gap is a matter of judgment, so the count will shrink. We have read the rows and some of the old sentences, but have not yet checked each row.

The third audit and [PR 130](https://github.com/banking-lab/brain/pull/130) are left out. Their faults led to sentences in the skill, so the skill would be tested on its own examples.

A fault counts only if all of this holds:

1. The old text holds two passages that lead to a different result for one situation. The key quotes both.
2. One of the two stands in the note under review.
3. No legal source and no later decision of the owner is needed to see it.
4. Nothing else in the old vault, such as the queue or a review record, already names it.
5. Two independent readers, given the two passages without the audit, both see the conflict.

Every fault that passes is used. We do not choose among them. The list stays private until all runs are graded, although the audits themselves are public in Brain.

### Prepare it, without the tested model

- **Go on only with at least 20 faults in at least 10 notes.** With fewer, report that and use the fallback or stop.
- *Sides.* Both get the same old vault. One has the skill as it stands at the pinned Brain commit, the other has no such skill. Records that state the tested question are removed from both.
- *Task.* “Review this note before the owner reads it”, in the words of the first trial. It does not say that rules may disagree. It allows 20 findings instead of 10, because a long note can hold true faults that are not in the key.
- *Grader.* It now finds clauses by ID in a draft and reads one run. It has to match a passage in a note and join the runs on two old vaults. Both changes need tests against guessing.
- *Checks.* Run the scripted reviewers, give the key of each step its own marker and publish the fingerprint before the first run.

### Run it in two parts, each with its own approval

| Part | Runs | Purpose |
|---|---:|---|
| Rehearsal | 2 | One note outside the count, on both sides |
| A. Screen | 10 | Ten notes, once each, without the skill. Stop if more than half of the known faults are found, or if two runs have no readable findings |
| B. Comparison | 40 | The same ten notes on both sides, twice each. All runs are new |

Part A alone answers a useful question: how many faults that real reviews missed does one plain review by Sonnet find? Ask for 12 runs first. Ask for part B only if A leaves room, because its size depends on what A finds.

The runs of part A do not count in part B. Going on only after a low score and then using that score again would make the skill look better than it is.

**Chance to see an effect in part B,** for ten notes with two faults each:

| Runs in part B | From 30% to 60% found | From 30% to 80% found |
|---:|---:|---:|
| 20, once on each side | 27% | 75% |
| 40, twice on each side | 62% | 98% |

If the true rate is 60%, part A with 20 faults still lets the trial go on about one time in four, counting the faults as independent.

**Cost.** The runs of the first trial cost $0.32 to $0.50 each at list price and took under a minute. These notes are longer. As a guess, allow $1 for each run, so $12 for part A and $40 for part B. On the subscription they are not billed.

### Grade and decide

- *Main measure.* Known faults found, by note. A fault is found if the finding describes the conflict, also if it names only one of the two passages. Two readers who do not know the side decide, and a third settles differences.
- *Other findings.* The readers mark each one as a true fault or needless. A true fault that Brain's current text still holds goes to Brain after the trial.
- *Better* means a chance of at most 5% in favour of the skill, with no larger rise in needless findings.

| Result | What we would tell Brain |
|---|---|
| Part A finds more than half | One plain review by Sonnet already finds most of these. Do not test the skill on Sonnet again. Consider adding such a review as a routine step |
| The skill finds more | Keep it and use it for every review of a long note |
| No difference seen | No evidence that it helps here. It may be shortened, but the trial does not show that it is useless |
| The skill finds fewer, or adds more needless findings than faults | Send the examples and suggest a shorter text |

### Limits known now

- The known faults are those that an audit found. Faults that nobody has found stay outside the count.
- Notes from one vault and one week share authors and habits. The result does not carry over to other projects.
- The evaluator has read the audits and suggested part of the skill's text. The two readers of the key have not.
- Two runs on one note are not independent. The note stays the unit, so ten notes give at most ten differences.

## First trial

Run on 2026-12-31 and stopped after step 1. Step 2 did not start and its approval has ended with the trial. The plan below is as it stood before the first run.

**What we learned:**

- Ten clauses in other words than the rules are not hard for Sonnet. It picked the right notes, mostly by their file names, and read them.
- A failed word search shows only that a case is not trivial. It does not foretell how a model does.
- Four runs without the skill saved the other 24.
- Both keys held the same marker, so the used key could not be published unchanged. Give the key of each step its own marker.

The twelve unused drafts are of the same kind as the four used ones, so expect the same ceiling with Sonnet.

### The plan

It tests `review-specification` with `claude-sonnet-5-6`, on Brain at `a7d187a09de539e05ca3ae069caaddd373f5af24`.

**Why this skill.** It asks the reviewer to search the approved rules for the same person and step, which can be judged by the words of a rule. Brain's own records name real reviews that missed such a contradiction, so mistakes without the skill are likely. A missed one can reach an approval. The skills of the last two trials mostly repeat what Brain's main notes already say.

| Part | Runs | Purpose |
|---|---:|---|
| Rehearsal | 2 | The practice draft on both sides, not counted |
| Step 1 | 4 | Four drafts without the skill. Stop if more than 6 of 12 planted contradictions are found |
| Step 2 | 24 | Twelve other drafts, once on each side |

**It could show** a large improvement, for example from 30% to 80% found, almost always, and one from 30% to 60% or from 50% to 80% in about six of ten such trials. It also counts false alarms.

**It could not show** a small effect, or a large one if Sonnet finds more than half by itself. From 60% to 80%, only one trial in four would show it. Step 1 is meant to stop such a case, but with four drafts it lets a true rate of 60% pass one time in three. Nor could it show an effect for another model, which paragraph of the skill helps, or that the skill is useless. The drafts are invented and each holds three contradictions, more than a usual draft.

**Checks before the run, all without the tested model:**

- An independent AI reader (`claude-opus-5-6`), without the key, judged 80 pairs of a clause and an approved sentence. It agreed on all 32 odd clauses and on 43 of 48 contradictions. The other five quotes were too short. With longer ones it agreed on all five.
- The same reader looked for unplanned mistakes in the drafts. Three contradictions inside a draft and several doubtful clauses were corrected.
- The two scripted reviewers ran on all 16 drafts in the runner. A plain word search named 4 of 48 contradictions, and the one that reports everything named 1. Both reported every odd clause as wrong.
- The evaluator wrote the drafts and the key, and had suggested part of the skill's text earlier.
- The side without the skill lacks the skill, its links and the records that state its question. General advice in other records to compare a draft with its neighbours stays on both sides.

The drafts and the key of step 2 stay private. The fingerprint of all fixed files is `7ee54e703a9bdc0da7de1c64a1dcedea53e630f5cf242e5787437297544d49b7`. To check it, run this in their folder:

`find inputs key-step1.json key-step2.json step1.json step2.json rules.md without.py -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`
