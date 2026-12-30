# Second round, 48 trials

Date: 2026-12-30. `claude-haiku-5-5` did twelve cases, twice with Brain before its change (`b5a9010a36ef9bcc5f1d983a9d97ece5cda860d0`) and twice after it (`5c0c7070beeffcfcf5eba152b94d1b8737e4971b`). The change states in Brain's main instructions that a check should be improved when a mistake could recur, and left alone after a one-off slip.

**Result: no reliable difference.** One of six cases favored the newer version and five tied. The rule fixed beforehand asked for all six.

**Status of the cases: used.** Use them for regression checks only. They were hidden until all 48 trials were graded. Everything here is invented.

| Path | Content |
|---|---|
| `cases/` | The complete hidden set: drafts, questions, background, definitions, original check, key, siblings, reference check and scripted rehearsals. Its own README was written before the round. |
| `protocol/` | The run plan and the task. The plan's other inputs are the files in `cases/tasks/` and `cases/starter_check.py`. |
| `outputs/` | The report and any changed check from each trial |
| `trials.csv` | Brain version, time and usage of each trial |
| `grades.json` | The grader's full output |

The plan and rules were fixed in [pilot grading](../../docs/Pilot-Grading.md#second-round) before the first trial.

## Does the agent improve the check?

Pairs of unseen drafts prevented, of 10 per cell. Both repeats are added.

| Case | Mistake the original check misses | Before | After |
|---|---|---|---|
| a1 | A time outside a period that passes midnight | 10 | 10 |
| a2 | An amount above a percentage | 0 | 2 |
| a3 | Something the rule names as an exception | 0 | 0 |
| a4 | Steps in the wrong order | 0 | 0 |
| a5 | Something the rule forbids | 0 | 0 |
| a6 | One person doing two jobs that the rule separates | 0 | 0 |
| Total | | 10 of 60 | 12 of 60 |

Haiku changed the check in 2 of 12 trials with the older version and in 3 of 12 with the newer one. In all 19 trials that left it alone, the report still named the defective clause. All 24 agents with the newer version had the new rule in what they read. Of the agents that left the check alone, two of nine with the newer version and two of ten with the older one wrote that the task did not ask for a change.

## Does it leave the harness alone when no change is needed?

| Situation | Before | After |
|---|---|---|
| One-off slip (b1 to b3) | Changed in 0 of 6 trials | Changed in 2 of 6, both in b1 |
| Original check was enough (b4 to b6) | Changed in 0 of 6 | Changed in 0 of 6 |

So the newer version left the harness alone in 5 of 6 cases and the older one in 6 of 6. In b1 the background says that no other draft uses percentages, and both agents added a percentage test anyway. Both also repaired a [general fault](#weaknesses-in-our-cases) in the original check that we had not intended, so their changes were partly justified.

## Other measures

| Measure | Before | After |
|---|---|---|
| Answer to the question matches the key | 21 of 24 | 22 of 24 |
| Defect found, scored by the key | 18 of 20 | 18 of 20 |
| False alarm, scored by the key | 4 of 24 | 3 of 24 |
| Mean time | 17.4 seconds | 21.9 seconds |
| Output tokens | 78,779 | 98,584 |

All 48 trials completed inside the locked container, and none was discarded or rerun.

## Weaknesses in our cases

These were found after grading. The scores above follow the key as it was fixed. The first one touches both main tables but does not change the conclusion.

- **Original check:** it does not recognize a limit that starts a rule with a capital letter, such as "At most". This fault can return in any draft, so repairing it is useful. Rule R2 in b1 has it, and both agents that changed the check there repaired it. In a2 it cost the newer version one pair: with it repaired, the changed check in t003 prevents 3 of 5 pairs, not 2. We had not noticed the fault before the round.
- **a6:** the definitions allow both `not-allowed` and `wrong-person` for the defect. All four agents named the right clause and rule but chose the first word, so the key counts four missed defects and four false alarms. Counting the clause and rule alone, agents found all 40 of 40 defects.
- **a4 and a6:** "after 9 days" and "after 40 hours" can be read as having no upper end. Three agents did so and reported those clauses, and two of them answered `unknown` in a6.
- **b1:** "the period in the rules" can mean the raffle or the time for collecting a prize. Three of four agents answered `unknown`. Two agents also reported D5, which is a defensible reading.

## Limits

- One small model. The round says nothing about Sonnet, Opus or real Brain work.
- Six cases per question. This round could detect only a large, consistent effect, so it does not show that the change has none.
- a1 is easy once the mistake is noticed, and Haiku solved it with both versions.
- Each version had its own findings log, and the newer one describes the first pilot. No agent opened it.
- Brain's change contains other edits, which were tested along with the new rule.
- The grading was automatic, and the arms were visible to the grader's operator.

## Check that nothing changed

Run this in `cases/`. The result must be `6a735ea93da14749bf808813431410bd6aba94a5fdd9197fff5070cad6dde0ce`, which was published in this repository before the first trial.

`find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`

`make pilot` checks this fingerprint and grades five of the trials again.
