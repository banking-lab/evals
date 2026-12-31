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

## First trial

Run on 2026-12-31 and stopped after step 1. Step 2 did not start and its approval has ended with the trial. The plan below is as it stood before the first run.

**What we learned:**

- Ten clauses in other words than the rules are not hard for Sonnet. It picked the right notes, mostly by their file names, and read them.
- A failed word search shows only that a case is not trivial. It does not foretell how a model does.
- Four runs without the skill saved the other 24.
- Both keys held the same marker, so the used key could not be published unchanged. Give the key of each step its own marker.

**Before another trial of this skill,** use a harder and more real setting, such as a long change with one contradiction, a mistake that a real review missed, or a smaller model. Test the side without the skill first. The twelve unused drafts are of the same kind as the four used ones, so expect the same ceiling with Sonnet. A new trial needs a new plan and the owner's approval.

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
