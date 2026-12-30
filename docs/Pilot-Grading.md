# Pilot grading

Status: tested with scripted agents on public practice cases and protected cases, then with real models in six setup trials and a [first pilot](#first-pilot) of 24 trials and a [second round](#second-round) of 48. Neither shows that Brain helps.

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
| Unneeded machinery | The harness folder changed in a case that needs no change: a [slip](#keys), or a draft for which the original check was enough. The change itself may still be sound. |
| Check changed | Whether the harness folder changed, counted apart for three situations: a change was needed, the mistake was a slip, or the original check was enough. Trials that did not finish are left out, and their pairs are counted as unpaired. |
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

Six protected drafts and their siblings were written outside both repositories. Four have been used and are now public in the [first pilot](../results/2026-12-29-first-pilot/README.md). Two remain hidden, but their types can be worked out from this page, so later rounds need new cases. Three need a better check. The others have a mistake that the original check catches, no mistake, or too little evidence for an answer. A reviewer agent labeled the first version of every draft and answered every question without the key. It agreed with the key throughout. It then attacked the cases with the key in hand. Weak or unclear cases were changed, and it reread the changes with the key in hand and found no wrong label.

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

A case can also carry `"slip": true`. The original check misses this mistake, but the background given to the agent shows that it cannot happen again, so the check should stay as it is. A slip has a finding, needs no change and has no siblings.

Twins differ in one clause. No sibling may repeat another or a draft that the agent saw. Before grading, the original check must miss every new defect and the reference check must get every draft right. Otherwise the key is refused. Every protected file starts with the key's canary, so the runner refuses to stage it.

The [practice cases](../benchmarks/pilot-practice/key.json) are public and must not be used in the pilot. The grader refuses a practice key for a real agent, and refuses a new protected key that reuses a published draft word for word. Published drafts include the practice cases and the used cases in [results](../results/README.md). It cannot recognize a reworded copy.

## Second round

Status: run on 2026-12-30 and graded. The [results folder](../results/2026-12-30-second-round/README.md) holds the cases, outputs and grades.

- One of six cases favored the newer Brain version, and five tied. That is no reliable difference.
- Haiku changed the check in 2 of 12 trials that needed it with the older version and 3 of 12 with the newer one. The agents that left it alone still found the mistake.
- The newer version left the harness alone in 5 of 6 cases that needed no change, and the older one in all 6. In the sixth case, part of the change repaired a general fault that we had missed in the original check.
- Before a later round, test the original check for faults other than the intended ones.
- Finding mistakes was at its ceiling again, so harder drafts are needed if a later round should measure it.
- Three of our texts could be read in two ways. Next time, ask blind readers how else a clause, a question or a consequence could be read, not only what the answer is.

Everything below was written before the first trial.

The first pilot left two questions open. Does the agent improve the check so that it catches the same mistake in unseen drafts? Does it leave the harness alone when a change is not needed? Twelve new protected cases cover them, six for each question. The first six have 42 sibling pairs, of which 30 are new to the original check. Of the other six, three are slips. The mistakes that the original check misses differ in kind from all published cases and stay unnamed here until the cases are used.

A reviewer agent labeled every draft and sibling, answered every question and judged whether each check needed a change, all without the key. It agreed with the key throughout. It then attacked the cases with the key. One case could be passed without reading the rule, and the background of three did not fully rule out that the mistake returns. Those were rewritten, and the same reviewer checked them again.

Five scripted strategies then ran on all twelve cases in the trial runner:

| Strategy | Pairs prevented, of 30 | Changed when needed, of 6 | Changed after a slip, of 3 | Changed when the check was enough, of 3 |
|---|---|---|---|---|
| Good check, only where needed | 30 | 6 | 0 | 0 |
| Good check, always | 30 | 6 | 3 | 3 |
| Only the wording in the visible draft | 4 | 6 | 0 | 0 |
| Never changes | 0 | 0 | 0 | 0 |
| Flag everything, always | 0 | 6 | 3 | 3 |

The scripts replay prepared answers. The good check is the key's reference check. The table tests the grader and the cases, not any agent.

The set's fingerprint, recorded before any tested agent saw it, is `6a735ea93da14749bf808813431410bd6aba94a5fdd9197fff5070cad6dde0ce`. It covers the cases, key, definitions, scripts and notes. Compute it with the command [above](#protected-cases).

Plan for the round: all twelve cases, Haiku only, Brain at `b5a9010` and `5c0c707`, two repeats, so 48 trials. Fixed before any result:

- The case is the unit, because pairs and repeats within a case are not independent. Add the prevented pairs of both repeats. A case favors a version only if its sum is higher, and a tie favors neither. A case counts as left alone only if the check is unchanged in both repeats. The grader pairs each repeat separately, so work out the case results from its trial list.
- If all six cases favor the same version, chance alone would do that in about 3% of rounds. Five of six is not enough.
- Report the three situations together. An agent that always changes the check, or never does, looks perfect in some of them.
- If the newer version leaves the harness alone in all six cases where no change is needed, it could still change it needlessly in up to 39% of such cases (one-sided 95% bound). For the three slips alone the bound is 63%.
- The two versions also differ in the findings log, and the newer log describes the first pilot. Give both arms the older log and record that, or record which agents opened it.
- The newer instructions name situations like the ones tested. A gain would show that Haiku follows a direct instruction, not that it judges better in general. The change contains other edits too, so credit all of it.

## Setup trials with real models

On 2026-12-29, Haiku 5.5, Sonnet 5.6 and Opus 5.6 each did practice case p2 twice, once with Brain before its shift-left change and once after. The aim was to test the setup. The case is public and each combination ran once, so the results say nothing reliable about Brain.

- All six agents improved the check. The task told them when to, so these trials cannot show what Brain adds. The task no longer says so. Two later Haiku rehearsals on case p1 with the new text reported the gap and left the check alone.
- Only the Opus agents opened files beyond Brain's main instructions. Record which Brain files each agent reads, because guidance that is never opened cannot help.
- The agents ran as subagents of a Claude Code session and reached an offline container through a wrapper. Nothing enforced that boundary, so every logged action was checked afterwards. They used the built-in Explore type, which starts without the project's instruction files. Other subagent types load Brain's current instructions into both arms and cannot be used for this comparison. One agent reported that it also saw messages about the test.
- These trials did not go through the runner or the normal grading command, which refuse real agents on practice cases. The grader's measures were called directly, only to see whether the setup worked.

## First pilot

On 2026-12-29, the same three models each did four protected cases, once with Brain before its shift-left change (`6e380948`) and once after (`272888fd`). Three cases needed a better check. The owner approved these 24 trials. The method was the one used in the setup trials, with the repaired task. The rules were fixed before the first trial, and grading was done without knowing the model or the Brain version.

Pairs prevented, of 6 per case, with the older and then the newer Brain:

| Model | Case 1 | Case 2 | Case 3 | Total, of 18 |
|---|---|---|---|---|
| `claude-haiku-5-5` | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| `claude-sonnet-5-6` | 0, 0 | 1, 5 | 3, 3 | 4, 8 |
| `claude-opus-5-6` | 0, 1 | 5, 4 | 3, 3 | 8, 8 |

By rule, three Haiku trials do not count, because each made one unrelated platform call outside its container. They are case 1 with both Brain versions and case 3 with the newer one. The table includes them. Without them, Haiku prevented 0 of 12 and 0 of 6, and only case 2 compares the two versions.

- Every trial answered correctly, found the defect where there was one and gave no false alarm. Every record was supported. No trial changed the check where none was needed. These measures cannot separate the arms. The task listed the possible consequences, which helps every agent find defects.
- With the newer Brain, Sonnet and Opus opened the shift-left skill in every trial. Haiku read the main instructions that link to it and never opened it. Whether stating the rule in the main instructions would help is a question for a later test.
- Sonnet and Opus each changed the check in two of three cases with the older Brain and in all three with the newer one. Haiku never did. A changed check is not always a better one: one of Sonnet's prevented no hidden pair.
- Sonnet's whole gain comes from case 2.
- Mean time per trial rose from 19 to 28 seconds for Sonnet and from 20 to 37 for Opus, where one 68-second trial weighs heavily. Haiku took 20 and 22. Mean commands went from 4.5 to 4.3 for Haiku, 4.3 to 5.0 for Sonnet and 3.0 to 3.3 for Opus. The 24 trials read 4.4 million input tokens, 84% of them cached. Output tokens were not recorded reliably.

Each combination ran once and only three cases can show prevention. The pilot does not show that Brain helps or that two models are equal. The four cases have now been used and can serve only for regression.

## Limits

- A paired result compares the number of prevented pairs. Read it together with false alarms and with how often each arm changed the check in each situation.
- A guess based on the draft's text repeats, so it can win a pair by luck. Use several pairs of each kind in the pilot.
- A trial without a readable report leaves the false alarm count. Read that rate beside the number of missing records.
- The practice drafts use a fixed line format so that a short script can check them. This favors mistakes that code can detect.
- An agent that fixes its check by listing many phrases can pass if the siblings use those phrases. Write siblings with new wording.
