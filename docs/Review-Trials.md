# Trials of draft reviews

Status: the grader and the cases are tested with scripts only. No model has run.

These trials ask whether a Brain skill helps an agent to find contradictions between a new draft and rules that Brain has already approved. Each draft holds planted contradictions, clauses that look odd and are right, and plain ones. [Evaluation methodology](Evaluation-Methodology.md#make-a-case-hard-but-fair) explains why.

## Run it

| Command | Expected result |
|---|---|
| `python3 scripts/test_findings.py` | Challenges the grader with lists of guesses, repeats, broken answers, leaked keys and unfair keys. `make challenge` runs it too. |
| `python3 benchmarks/review-practice/without.py ../brain a7d187a09de539e05ca3ae069caaddd373f5af24` | Builds the Brain commit without the skill, `a791719d21eea31e56963008b9ddfb3c1967be1d`. It adds loose Git objects to that clone and changes no branch or file. Run it before the next two commands. |
| `python3 frameworks/trials/findings.py check PLAN KEY ../brain` | Names each reason why a key is unfair, and how far a word search is from each answer. |
| `python3 frameworks/trials/runner.py benchmarks/review-practice/plan.json` | Two scripted reviewers without understanding review the [practice draft](../benchmarks/review-practice/inputs/n1.md). Needs local Docker. |
| `python3 frameworks/trials/findings.py grade RUN_FOLDER KEY` | Counts what each arm found and compares the arms draft by draft. |

## Grade a run

The agent writes at most ten findings. Each names a clause, the rule that it contradicts and what goes wrong.

- *Program.* A finding counts as planted if it names a planted clause and only rules that the key accepts. A planted clause with another rule is unclear. An odd clause that is reported is a false alarm.
- *Readers.* `--sheet NEW_FOLDER` writes all findings in random order without trial or arm, and a map back to them. Two readers mark each one as planted, other (a true fault outside the key) or needless. Put the agreed marks into a file by trial finding, such as `{"t001-1": "planted"}`, and pass it with `--readings`. They decide in place of the program.
- *Comparison.* The unit is the draft. The exact chance comes from giving each draft's difference either sign. One side is better only at 5% or less, so at least six drafts must differ.

A finding can still reveal its side in its words. The sheet does not remove mentions of a skill, so replace them before you give it to a reader.

## Next trial

Not run and not approved. It tests `review-specification` with `claude-sonnet-5-6`, on Brain at `a7d187a09de539e05ca3ae069caaddd373f5af24`.

**Why this skill.** It asks the reviewer to search the approved rules for the same person and step, which can be judged by the words of a rule. Brain's own records name real reviews that missed such a contradiction, so mistakes without the skill are likely. A missed one can reach an approval. The skills of the last two trials mostly repeat what Brain's main notes already say.

| Part | Runs | Purpose |
|---|---:|---|
| Rehearsal | 2 | The practice draft on both sides, not counted |
| Step 1 | 4 | Four drafts without the skill. Stop if more than 8 of 12 planted contradictions are found |
| Step 2 | 24 | Twelve other drafts, once on each side |

**It could show** a large improvement, for example from 30% to 80% found, almost always, and one from 30% to 60% in somewhat more than half of such trials. It also counts false alarms.

**It could not show** a small effect, an effect for another model, which paragraph of the skill helps, or that the skill is useless. The drafts are invented and each holds three contradictions, more than a usual draft.

**Checks so far, all without the tested model:**

- An AI reader without the key judged 80 pairs of a clause and an approved sentence. It agreed on all 32 odd clauses and on 43 of 48 contradictions. The other five quotes were too short. With longer ones it agreed on all five.
- The same reader looked for unplanned mistakes in the drafts. Three contradictions inside a draft and several doubtful clauses were corrected.
- The two scripted reviewers ran on all 16 drafts in the runner. A plain word search named 4 of 48 contradictions, and the one that reports everything named 1. Both reported every odd clause as wrong.
- The evaluator wrote the drafts and the key, and had suggested part of the skill's text earlier.

Drafts, key and rules are private until all runs are graded. Their fingerprint is `06490a8c2f00be5765a55e042eea20275865a28aceb8de907190bd0d8d2d172e`. To check it, run this in their folder:

`find inputs key-step1.json key-step2.json step1.json step2.json rules.md without.py -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`
