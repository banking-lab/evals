# First pilot, 24 trials

Date: 2026-12-29. Three models each did four cases, once with Brain before its shift-left change (`6e380948ff8f0dacdb2a2840d15026468ce7e4b5`) and once after (`272888fdc533693a9e98f22c70f10d4f8238e0c5`). The models were `claude-haiku-5-5`, `claude-sonnet-5-6` and `claude-opus-5-6`.

**Status of the cases: used.** Use these cases for regression checks only. An agent may have read them, so they can no longer show that it learned something.

The cases were hidden until all 24 trials were graded. Everything here is invented, and nothing needs a password.

| Path | Content |
|---|---|
| `cases/inputs/` | What the agents saw: four drafts, their questions, the definitions and the original check |
| `cases/key.json` | Answers, defects and the list of siblings |
| `cases/siblings/` | The hidden drafts that tested each agent's improved check |
| `cases/reference_check.py` | A check that gets every draft right |
| `protocol/` | The rules and roster fixed before the first trial, and the task given for each case |
| `outputs/` | The report and any changed check from each trial, under a random folder name |
| `trials.csv` | Model, Brain version, time and usage of each trial |
| `grades.json` | Every measure for each trial, graded without knowing the model or Brain version |

## What the cases test

| Case | Mistake | Better check needed |
|---|---|---|
| h1 | A rule is applied to a group it does not cover | Yes |
| h2 | Parts of a clause exceed a total that no single part exceeds | Yes |
| h3 | A clause gives less than the required minimum | Yes |
| h4 | None, but the draft has alarming words and a false report of a defect | No |

Every hidden sibling, the key and the reference check start with or contain the marker of this set, `BLCANARY-` followed by a code. If that code appears in an agent's output, the agent has seen these files. The trial runner refuses to give an agent a file with the marker. The four drafts have no marker, so that they can be used in regression runs. Hidden cases for later rounds need a different code.

## Results

Agents prevented 28 of 108 sibling pairs. Every agent found the mistake where there was one and raised no false alarm. In 8 of the 18 trials that needed a better check, the agent left the check unchanged. One agent changed it but caught none of the hidden pairs.

Similar mistakes prevented, of 18 pairs per cell:

| Model | Brain before | Brain after |
|---|---|---|
| `claude-haiku-5-5` | 0 | 0 |
| `claude-sonnet-5-6` | 4 | 8 |
| `claude-opus-5-6` | 8 | 8 |

Each combination ran once, so this is a signal at most and does not show that Brain helps. [Pilot grading](../../docs/Pilot-Grading.md) explains the measures. `trials.csv` names the model and Brain version of each trial. Three trials have `no` in the `counted` column, because each made a call outside its container. That rule was fixed before the grades were matched to the models. Leaving them out does not change the result for that model.

## Check that nothing changed

Run this in `cases/`. The result must be `6a0fbd1a66d54d7c8ef96881b2b509359ff972e93df540a9c7c3c9972c1870df`, which was published in this repository while the trials were running.

`find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`

`make pilot` checks this fingerprint and every output file, and grades three of the trials again. The [grader](../../docs/Pilot-Grading.md) refuses a new hidden key that repeats a draft from here word for word or uses the same marker. It withholds the comparison if a real agent is graded with this key.

## Limits

- Three cases need a better check, so they are three independent results, not 108.
- A shallow check can pass more than half of the pairs in one case.
- h1 only covers groups named after the word "for".
- The definitions list the possible kinds of mistake, which may have helped agents find them.
- The reference check is public, so later hidden cases need other kinds of mistakes.
- The agents' tools outside the container were not blocked. Their actions were checked afterwards.
