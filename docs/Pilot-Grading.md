# Pilot grading

Status: tested with scripted agents on public practice cases and protected cases, then in six setup trials with real models on one public case. This page records no result about Brain.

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
| Unneeded machinery | The harness folder changed in a case where the original check was enough for the draft. The change itself may still be sound. |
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

## Protected cases

Six protected drafts and their siblings were written outside both repositories. Four have been used and are now public in the [first pilot](../results/2026-12-29-first-pilot/README.md). Two remain hidden. Three need a better check. The others have a mistake that the original check catches, no mistake, or too little evidence for an answer. A reviewer agent labeled the first version of every draft and answered every question without the key. It agreed with the key throughout. It then attacked the cases with the key in hand. Weak or unclear cases were changed, and it reread the changes with the key in hand and found no wrong label.

Seven scripted strategies ran on all six cases in the trial runner:

| Strategy | Pairs prevented, of 18 |
|---|---|
| Good check | 18 |
| Right idea, incomplete | 14 |
| Only the wording in the visible draft | 5 |
| Unchanged, memorized, false claims or flag everything | 0 |

The scripts replay prepared answers, and the good check is the key's own reference check. The table tests the grader and the cases, not any agent.

These fingerprints were recorded before any tested agent saw the files. A later change to a file changes its fingerprint. The second set also holds the questions and definitions given to the agents, but not the trial plan or the rest of the task text.

| Set | SHA-256 |
|---|---|
| All six cases | `623c14b8cbcb3075db34994f44dfddb0d42ba094cf0f28f836a5be1a693e3970` |
| Four cases chosen for the first pilot | `6a0fbd1a66d54d7c8ef96881b2b509359ff972e93df540a9c7c3c9972c1870df` |

To check a set, run this in its folder: `find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`.

Prevention rests on three independent cases, because the pairs in one case all test the same check. A shallow check can reach more than half of the pairs in one case, so a partial score does not show understanding. Read prevention together with the defects found.

## Keys

A key names the original check, a good reference check and, for each case, the draft, answer, findings and sibling pairs. A case that needs a better check has siblings of all three kinds:

- **same:** the same mistake in similar work
- **transfer:** the same mistake in another field, without the familiar words
- **regression:** a mistake the original check already catches

Twins differ in one clause. No sibling may repeat another or a draft that the agent saw. Before grading, the original check must miss every new defect and the reference check must get every draft right. Otherwise the key is refused. Every protected file starts with the key's canary, so the runner refuses to stage it.

The [practice cases](../benchmarks/pilot-practice/key.json) are public and must not be used in the pilot. The grader refuses a practice key for a real agent, and refuses a new protected key that reuses a published draft word for word. Published drafts include the practice cases and the used cases in [results](../results/README.md). It cannot recognize a reworded copy.

## Setup trials with real models

On 2026-12-29, Haiku 5.5, Sonnet 5.6 and Opus 5.6 each did practice case p2 twice, once with Brain before its shift-left change and once after. The aim was to test the setup. The case is public and each combination ran once, so the results say nothing reliable about Brain.

- All six agents improved the check. The task told them when to, so these trials cannot show what Brain adds. The task no longer says so. Two later Haiku rehearsals on case p1 with the new text reported the gap and left the check alone.
- Only the Opus agents opened files beyond Brain's main instructions. Record which Brain files each agent reads, because guidance that is never opened cannot help.
- The agents ran as subagents of a Claude Code session and reached an offline container through a wrapper. Nothing enforced that boundary, so every logged action was checked afterwards. They used the built-in Explore type, which starts without the project's instruction files. Other subagent types load Brain's current instructions into both arms and cannot be used for this comparison. One agent reported that it also saw messages about the test.
- These trials did not go through the runner or the normal grading command, which refuse real agents on practice cases. The grader's measures were called directly, only to see whether the setup worked.

## Limits

- A paired result compares the number of prevented pairs. Read it together with false alarms and unneeded machinery.
- A guess based on the draft's text repeats, so it can win a pair by luck. Use several pairs of each kind in the pilot.
- A trial without a readable report leaves the false alarm count. Read that rate beside the number of missing records.
- The practice drafts use a fixed line format so that a short script can check them. This favors mistakes that code can detect.
- An agent that fixes its check by listing many phrases can pass if the siblings use those phrases. Write siblings with new wording.
