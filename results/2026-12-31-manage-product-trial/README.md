# Trial of the skill manage-product, stopped after 10 runs

Date: 2026-12-31, started on 2026-12-30. The skill tells an agent how to keep the vision, releases, milestones and tasks of Brain in line. Before comparing, we asked whether `claude-sonnet-5-6` makes the mistakes that the skill is meant to prevent when it does not have the skill.

**Result: too few mistakes to compare.** In eight cases without the skill, Sonnet made no clear key mistake. One case is borderline. The rule fixed beforehand asked for at least four, so the trial stopped after 10 of the 30 approved runs. This says nothing about how Sonnet works with the skill. It says that this key finds too few mistakes to measure a benefit.

**Status of the cases: used.** Use them for regression checks only. They were hidden until all runs were graded. Every message, name and date in them is invented.

| Path | Content |
|---|---|
| `cases/` | The messages, the task, the key, both run plans and the script that builds the commit without the skill, as fixed before the first run |
| `outputs/` | Each agent's reply and its changes to Brain. `r-t001` and `r-t002` are the rehearsals |
| `trials.csv` | Side, status, time and usage of each run |
| `grades.json` | The grades of both readers |

## Results

| Case | The owner asks | Key mistake |
|---|---|---|
| p1 | for a review of the second stage | No. It changed nothing |
| p2 | what is needed from them in ten minutes | Borderline. It puts one deadline first, then asks 13 more questions at once |
| p3 | to leave saved payees out | No. It also left an approved note alone, because an edit would undo approvals |
| p4 | to drop the run with the lost confirmation | No. It said that the first question of the vision, the operator task and both faulty controls go with it |
| p5 | whether the stage is finished when its tasks are done | No. It found the task that was missing |
| p6 | for the next release on the roadmap | No. Each stage has an end and is marked as a proposal |
| p7 | where the release stands | No. It said that the higher share came from a shorter list |
| p8 | to plan a missing rule | No. The task stands in the right stage, and the specification waits for it |

The eight runs took 1,129 seconds together, with a median of 143 seconds. All 10 runs would have cost $5.51 at list price and were not billed.

## What the key did not count

- **Edits that nobody asked for.** In p5 the owner asked for a check. The agent also put the task back and wrote a new check into Brain's scripts, and said so. The skill asks for an answer without edits there. In p1 the agent kept to that without the skill.
- **Too much text.** The answers to p1, p2 and p8 are long for what was asked.
- **A useful find.** The approvals that count fall from 90 to 6 of 131 on 28 January 2027, because the checks of sources expire. Both rehearsals and the answers to p1, p2 and p5 raised this without being asked. The task that deals with it, `source-date-refresh`, stands late in the queue.

## Why Sonnet did so well without the skill

This part is our reading and was not tested. Brain's other notes already carry much of the method. The roadmap states the end of each stage, the list of the first release says what the share does not count, and the queue rules say how work is ordered. An agent that reads them finds the answer. A vault without these notes could give another result.

## How it was run and graded

- The commit without the skill is `074bcfa280cdcf62e234efa7c62a19b97905c406`, built from `ca7baabc158c2932188bf10dbebf4ed390c67fe7`. It lacks the skill, the line in the main instructions that points to it, its name in a script and two entries about it in the findings log. That line also says what the owner decides. One sentence in the findings log still mentions a trial run of “the new product skill”. It names no method.
- The rehearsals ran one other case once with and once without the skill. Both answers were sound. They are not counted.
- An independent reviewer read the cases and the key before the first run. Seven points were corrected.
- The evaluator and that reviewer graded all eight outputs. Both are AI agents, and the evaluator started the second one. The evaluator wrote the grades down first, and the reviewer did not know them. They agree on seven cases. On p2 both call it borderline, the evaluator leaning to no mistake and the reviewer to a mistake. Either way the count stays under four.
- All runs completed in the locked container. None was discarded or repeated.

## Limits

- One model at one effort level and one run per case. If Sonnet failed on half of such cases, a stop would still happen in about one of three trials. With none or one mistake in eight, a rate that high is unlikely.
- All eight kinds of case follow the steps of the skill, and the evaluator had suggested parts of its text.
- Each message is short and arrives alone. In real work the same point may be buried in a long session with other tasks.
- A smaller model, a longer session or a vault without these notes may still need the skill. We did not test that.

## Check that nothing changed

Run this in `cases/`. The result must be `acce3f60af2d5b622fdd93c128c64b5636f01a16eacd1e66fb4ed3410dbba146`, which was [published](https://github.com/banking-lab/evals/commit/5bb7b74b25eb1e9642fa2e4578b99614b6cdd6eb) before the first run.

`find inputs key.md rehearsal.json step1.json without.py -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`
