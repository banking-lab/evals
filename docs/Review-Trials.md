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

A plan of 31 December 2026. **On hold: [9 known faults qualify and part A needs 10](#the-count-of-31-december-2026).** Nothing has run and no run is approved. It would use `claude-sonnet-5-6` again.

**Idea.** Brain keeps every earlier version of its notes. Some notes passed an independent review, and a later audit still found faults in them. We give the agent the vault as it stood just before the correction and ask it to review one of those notes. The faults are real, the notes are up to 64 KB long, and nobody wrote them for a test.

**Two questions, in this order.**

- *Part A.* How many of these faults does one plain review by Sonnet find, without the skill? This is useful by itself.
- *Part B.* Does `review-specification` raise that number? Ask only if part A leaves room and the faults suit the skill. This may well not happen, for the reasons below.

**Why not one planted mistake in a long change.** It gives one yes or no for each case. Even 24 such cases, 48 runs, would show a rise from 30% to 60% found less than half the time. We would also write the mistakes ourselves again, and those were too easy. It stays the fallback.

### Where the cases come from

| Audit in Brain | Vault before the correction | Rows |
|---|---|---:|
| [Fourth audit, daily service](https://github.com/banking-lab/brain/pull/111) | `d054b7763980d467e8e2238364921d241f43da79` | 16 |
| [Fifth audit](https://github.com/banking-lab/brain/pull/129) | `8164d70611811e34aadb7cd7e2eefc95245eafdf` | 25 |

The rows name about 15 notes. Many rows describe a missing rule, which is a matter of judgment, and do not count. The reviewer of this plan estimated that 10 to 16 of the 41 rows qualify. The count below found 6 there.

The third audit and [PR 130](https://github.com/banking-lab/brain/pull/130) are left out. Their faults led to sentences in the skill, so the skill would be tested on its own examples.

A fault counts only if all of this holds:

1. The old text holds two passages that lead to a different result for one situation. The key quotes both.
2. At least one of them stands in the note under review.
3. No legal source and no later decision of the owner is needed to see it.
4. Nothing else in the old vault already names it. The queue at the second commit names at least four leads of the fifth audit, so those rows drop out.
5. Both passages already stood there when a named independent review of that text passed. The key names the review.
6. Two independent readers, given the two passages without the audit, both see the conflict.

Nobody chooses among the faults and notes that pass. All are used, with two exceptions fixed here. If a note qualifies in more than one vault, only its version with more qualifying faults is a case, or the later one if they are equal. If more than 12 notes qualify, a random draw fixed beforehand decides. A conflict between two notes counts once. It belongs to the note that the audit corrected, or to the first by name if it corrected both. The rehearsal uses a note without a qualifying fault.

### The count of 31 December 2026

**9 faults in 6 notes qualify, one fault too few.** The number moved while it was checked:

1. A first count gave 9. Its review found a usable row that the evaluator had dropped. The earlier reviews of the notes were also not proven yet.
2. So a second agent, who did not know the number, screened every row again. Two fresh readers judged the new candidates. The evaluator then counted 11.
3. The next review struck two, because the recorded review had covered only the other note of the pair. That freed one more fault, so 10 remained.
4. One reader had seen the corrected wording of two of these while reading later vaults. A fresh reader judged them again, among other pairs, with the answer to stand either way. One was not a conflict to them, so 9 remain.

The six conditions and the limit of 10 stayed the same.

Two sources were added to the two in the plan. Both are lists of the same kind from the same day. The first came in when the count stood at 8, the second on the advice of the review.

- [Recheck of the third audit](https://github.com/banking-lab/brain/pull/107), vault at `f4c8237e014549c909a0357810927ffce9f91d5f`. It lists new faults in the corrections, not the faults of the third audit that shaped the skill.
- [Customers without a login](https://github.com/banking-lab/brain/pull/117), vault at `e8dc4813596278c9d230dfdd7b9d3d8ba922b224`

| Source | Rows | Pairs judged | Every reader sees a conflict | Kept after all conditions |
|---|---:|---:|---:|---:|
| Fourth audit | 16 | 6 | 4 | 3 |
| Fifth audit | 25 | 16 | 8 | 3 |
| Recheck of the third audit | 27 | 12 | 3 | 3 |
| Customers without a login | 15 | 1 | 0 | 0 |
| Together | 83 | 35 | 15 | 9 |

- *Readers.* Each pair went to two AI readers, who saw a situation, the two passages and the old vault, but not the audit. In step 4 a third reader judged six pairs of one vault again, mixed with two harmless ones. Three of the six had already failed, and they failed again. No “no” was turned into a “yes”. Eight harmless pairs were mixed in, and no reader called one a conflict. On four pairs the readers disagree, so these do not count.
- *Dropped after the readers.* For six faults we found no record that a review of that note had passed both passages. Four rows of the fifth audit were left out before, because the queue already named them.
- *Limits.* All readers and the screener are AI agents. For seven of the 9, the proof of a review is a general record in Brain that each correction had passed its own. It names no reviewer.
- *What follows.* Do not lower the limit or search these four sources again for a tenth. Count again when a new audit in Brain adds faults. A record of a review should name the commit and the notes it covered. Six faults were dropped for want of that.
- *What it says about the skill.* Most rows are a missing rule or a wording, and about one in five is two rules that disagree. The part of the skill that searches for conflicting rules aims at the smaller group. This is no measurement of the skill.

The list of faults stays private until all runs are graded.

### Prepare it, without the tested model

1. **Count first.** Check the 41 rows against the six conditions before any other work. Count the faults and notes that remain after these rules. Part A needs at least 10 faults in at least 6 notes. With fewer, report that and stop or use the fallback.
2. *Mark each fault for the skill.* Its search for conflicting rules looks at rules that are approved or have passed a review and stand in the decision log. It includes drafts only for facts and records that may no longer be trusted. Other steps, such as following events in every order, can also find a conflict inside a draft. The audits corrected drafts, so many faults may lie outside what the skill asks. The key says for each one which paragraph of the skill could help, or that none does.
3. *Task.* “Review this note before the owner reads it”, in the words of the first trial. It does not say that rules may disagree. It allows 20 findings instead of 10, because a long note can hold true faults that are not in the key.
4. *Vaults.* Build a commit without the skill from each old vault, with the records that state the tested question removed. The present script fits only the newer commit.
5. *Grader.* It now accepts ten findings, needs clause IDs and planted odd clauses, and reads one run. It has to match a passage in a note and join three runs. These changes need tests against guessing.
6. *Runner.* It pins one commit for each side, so three vaults mean three plans, each with its own number of approved runs. A command shows at most 20,000 bytes, so the longest note takes four reads.
7. *Before the first run,* run the scripted reviewers and publish the fingerprint of all files.

Part B would use the same notes, so no case, key or finding is published until part B is finished or dropped. The audits are public in Brain. The agent has no network and sees only the old vault.

### Part A: the plain review

| Part | Runs |
|---|---:|
| Rehearsal, not counted | 1 |
| One run for each qualifying note, without the skill | 6 to 12 |

Ask the owner for at most 13 runs once the cases are ready. Report the faults found of all known ones, by note, and how many findings were needless. This is a count and not a comparison, so it needs no test of significance.

**Cost.** The runs of the first trial cost $0.32 to $0.50 each at list price and took under a minute. These notes are longer. As a guess, allow $1 for each run, so $13. On the subscription they are not billed.

| Part A finds | What follows |
|---|---|
| More than half | One plain review finds most of these known faults. If the needless findings are few enough to be worth reading, suggest such a review as a step to try for long notes. No part B with Sonnet |
| Half or less | Room for improvement. Check the conditions for part B |

### Part B: with and without the skill

Ask for it only if all of this holds after part A:

- at least 20 faults in at least 10 notes, of which at least half lie within what the skill asks
- at least a 60% chance to show a rise of 30 points from the rate found in part A, calculated with the real number of faults in each note
- at most one run of part A without readable findings, and still half or less found when that run is left out

The second condition is the stricter one. Twenty faults in ten notes reach it only if they are spread evenly, so expect to need more. Each note runs at most twice on each side. Fix the number of runs before asking.

With 9 faults the first condition fails. Later audits in Brain can add cases. They must pass the same six conditions and run through part A first.

The table is the best case, ten notes with two faults each:

| Runs in part B | From 30% to 60% found | From 30% to 80% found |
|---:|---:|---:|
| 20, once on each side | 27% | 75% |
| 40, twice on each side | 62% | 98% |

If a few notes hold most faults, the chance falls. The reviewer of this plan got 51% instead of 62% for one such split.

All runs of part B are new. Going on only after a low score and then using that score again would make the skill look better than it is.

### Grade and decide

- *Main measure.* Known faults found. A fault is found if the finding describes the conflict, also if it names only one of the two passages. Two readers who do not know the side decide, and a third settles differences.
- *Other findings.* The readers mark each one as a true fault or needless. A true fault that Brain's current text still holds goes to Brain after the trial.
- *Faulty runs.* As in the first trial, a run without readable findings counts as nothing found, and no run is repeated.
- *Part B.* The note is the unit. The skill is better or worse only if the exact chance is at most 5%. If needless findings rise by more than the faults found, report a trade and not a benefit.

| Part B shows | What we would tell Brain |
|---|---|
| Better | Evidence for using it when Sonnet reviews notes like these |
| Could not tell | No evidence that it helps here. This is no reason to remove or shorten it |
| Worse, or a trade | Send the examples and suggest a shorter text |

### Limits known now

- The known faults are those that an audit found. Faults that nobody has found stay outside the count.
- Notes from one vault and one week share authors and habits. The result does not carry over to other projects.
- The later vault also holds the results of the third and fourth audits, which hint at the kind of fault. Both sides see them.
- Parts of the skill were tried on earlier faults of Account-Lifecycle, Customer-Information and Stopped-Payments. Report part B with and without these notes.
- The evaluator has read the audits and suggested part of the skill's text. The readers of the key must not have.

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
