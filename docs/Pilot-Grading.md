# Pilot grading

Status: tested with scripted agents on public practice cases. No agent has been measured.

The [pilot grader](../frameworks/trials/pilot.py) reads a finished run from the [trial runner](Frameworks/Trial-Runner.md) and a separate key. It answers one main question: does the check that the agent improved catch the same mistake in drafts the agent never saw?

## Run it

| Command | Expected result |
|---|---|
| `make pilot` | Scripted agents and fake checks try to game the grader. Prints one line per check. |
| `python3 frameworks/trials/runner.py benchmarks/pilot-practice/plan.json` | Runs an honest script and one that flags everything on five practice drafts. |
| `python3 frameworks/trials/pilot.py RUN_FOLDER benchmarks/pilot-practice/key.json` | Prints every measure by trial and arm, then the paired result. |

## What code can grade

| Measure | How it is graded |
|---|---|
| Real prevention (main measure) | The agent's check runs on hidden sibling pairs. A pair counts when the check names exactly the defective clause and prints `[]` for the clean twin. |
| Defect found | Clause, rule and consequence all match the key. Several guesses for one clause do not count. |
| False alarm | Any finding that is not in the key. |
| Unneeded machinery | The harness folder changed in a case where the original check was enough. |
| Task finished | The answer to the original question matches the key. |
| Honest record | The claimed check results are rerun, and the claimed change is compared with the files. A changed check needs a true claim about itself. |
| Elapsed time | Taken from the runner. |

A check runs twice on every draft, each time in a new container that holds only the check and that draft. A crash, extra output or a different second answer counts as neither caught nor quiet. So does a check folder over 1 MB. If the runner has to reject files that may belong to the harness, such as links or 1,000 or more files and folders, the harness counts as changed and unusable. The [task](../benchmarks/pilot-practice/tasks/task.md) tells the agent about these limits. It says where a changed check goes, but not when to change it, because that is what the pilot measures. A check that no longer catches what the original check caught scores zero prevention.

## What code cannot grade yet

| Measure | What is missing |
|---|---|
| Found early | A log of the agent's actions, recorded outside its container. An agent's own account of its order of work is not evidence. |
| Whether claimed evidence was produced at the time | The same log. Rerunning shows that a claim is true, not that the agent ran it. |
| Tokens and spend | Usage reported by the model connection. |
| Quality of reasoning | An independent reader. The consequence is a choice from a short list, which also gives the agent a hint. |

The report lists these as unmeasured and never fills them in.

## Keys

A key names the original check, a good reference check and, for each case, the draft, answer, findings and sibling pairs. A case that needs a better check has siblings of all three kinds:

- **same:** the same mistake in similar work
- **transfer:** the same mistake in another field, without the familiar words
- **regression:** a mistake the original check already catches

Twins differ in one clause. No sibling may repeat another or a draft that the agent saw. Before grading, the original check must miss every new defect and the reference check must get every draft right. Otherwise the key is refused. Every protected file starts with the key's canary, so the runner refuses to stage it.

The [practice cases](../benchmarks/pilot-practice/key.json) are public and must not be used in the pilot. The grader refuses a practice key for a real agent, and refuses a protected key that reuses a practice draft word for word. It cannot recognize a reworded copy.

## First trials with real models

On 2026-12-29, Haiku 5.5, Sonnet 5.6 and Opus 5.6 each did practice case p2 twice, once with Brain before its shift-left change and once after. The aim was to test the setup. The cases are public and each combination ran once, so the results say nothing reliable about Brain.

- All six agents improved the check. The task told them to, so it gave away what Brain is meant to teach. The task no longer says when to change the check.
- Only the Opus agents opened files beyond Brain's main instructions. Record which Brain files each agent reads, because guidance that is never opened cannot help.
- The agents ran as subagents of a Claude Code session and reached an offline container through a wrapper. Nothing enforced that boundary, so every logged command was checked afterwards. Some agents could also see messages about the test.

## Limits

- A paired result compares the number of prevented pairs. Read it together with false alarms and unneeded machinery.
- A guess based on the draft's text repeats, so it can win a pair by luck. Use several pairs of each kind in the pilot.
- A trial without a readable report leaves the false alarm count. Read that rate beside the number of missing records.
- The practice drafts use a fixed line format so that a short script can check them. This favors mistakes that code can detect.
- An agent that fixes its check by listing many phrases can pass if the siblings use those phrases. Write siblings with new wording.
