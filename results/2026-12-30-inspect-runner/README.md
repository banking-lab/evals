# A trial runner on Inspect AI, tested beside ours

- **Date:** 2026-12-30. **Model run:** none. All agents were scripts.
- **Versions:** Inspect AI 0.3.298, Claude Code and the container image as locked in this repository
- **Status:** a tryout. [runner.py](../../frameworks/trials/runner.py) is unchanged and stays the one in use.

## Recommendation

**Keep our own runner.** The new one fails three checks that ours passes, saves little code and is slower.

| | Our runner | On Inspect AI |
|---|---|---|
| Hostile checks passed | 46 of 46 | 46 of 49 |
| Grades on the [public plan](../../benchmarks/trial-isolation/plan.json) | As expected | The same |
| Time for its 12 trials, one after another | 17 seconds | 74 seconds |
| Average time for one trial | 1.0 second | 4.5 seconds |
| Lines in the functions that differ | 191 | 141, with the three gaps still open |

The most serious gap: **a candidate can escape its grade by printing one line.** It prints the text of a Docker error and ends with exit code 126. Inspect then reports a fault of the setup, so the trial counts as invalid and the whole comparison is withheld. On our runner the same candidate simply fails. An agent that uses Inspect's own tools, such as `bash`, is not affected.

This corrects our [first estimate](../2026-12-30-open-source-runners/README.md) of 300 fewer lines. That estimate counted the batch, the records and collecting files, which Inspect doesn't do in the way that our grader and checks need. Inspect takes over starting and removing the containers and passing commands to them. Most of what we saved there went into settings, checks and ways around its limits. About 50 lines are left, before closing the gaps.

The time matters little for trials with a model, which take minutes. It matters for our checks, which we run on every change to the runner.

Look at it again if we need something that Inspect has and we lack, such as its log viewer, its ready-made agents or containers on other machines.

## How the checks compare

Our runner has 28 checks in `make trials` and 15 in `make live`. On Inspect, 35 of these 43 ran as they are. The other 8 change the inside of our runner or expect its exact behavior, so [checks.py](checks.py) has 11 of its own in their place. Three more describe the gaps and ran on both runners. The totals differ for that reason.

The three gaps of the new runner:

- **Printed Docker errors.** Described above and in [a finding](../../docs/Upstream/Inspect-Printed-Docker-Error.md). The independent review of this report found it. Our first version had passed all its checks and called the new runner as safe as ours.
- **Slow start.** This is a mistake in our tryout, not in Inspect. Our own time limit includes the time that Docker needs to start the command. Inspect's own `timeout` option allows about ten seconds for that, as we checked afterwards. When we delayed Docker by three seconds, a candidate that needed one of its two seconds was recorded as `timeout`.
- **Output that is not text.** Inspect turns each unreadable byte into three. A candidate that wrote 30,000 such bytes was recorded as over the limit of 65,536.

Wrapping each command in a small program of our own, as we already do for trials with a model, could close them. We did not build that.

Other things that differ, without changing who is at fault:

- **Too much output.** Our runner stops a trial as soon as it passes the limit. Inspect lets the command go on, so an endless one ends at the time limit and is recorded as `timeout` instead of `output_limit`. Both count as a failure of the candidate.
- **Too much memory.** Our runner records `memory_limit`. The new one can record an ordinary failure with exit code 137.
- **Stopping the container.** On Inspect the container's main program belongs to another user, so the candidate cannot stop it. On ours it can, and the trial counts as its failure.
- **The command channel.** On ours a command can write to it, and the runner notices a forged reply. On Inspect a command cannot open it at all.
- **Logs.** We throw away Inspect's own log, because it repeats what the model wrote. Our records are the only ones.

## Ways around Inspect's limits

- It cuts long output without saying so and can keep far less than the limit. We allow more than we need and measure it ourselves. This is known, see [the findings](../../docs/Upstream/README.md).
- It returns an ordinary result with a negative exit code when Docker's client program is killed on our side. We treat that as a fault of the setup.
- It can take a killed container for a failed command. We [check that ourselves](../../docs/Upstream/Inspect-Killed-Container.md).
- Our workspace needs a switch that it calls [unsafe](../../docs/Upstream/Inspect-Memory-Volume.md).
- It allows one evaluation at a time in a process, so each check runs in its own.

## Limits

- The runner starts one evaluation per trial. One evaluation with many trials in parallel would be faster, but not one that runs them one after another. We did not build that, and ours could run trials in parallel too. In the first tryout, 12 other trials took about 27 seconds that way, four at a time.
- The times come from one run each on one Linux computer. An earlier pair gave 15 and 65 seconds.
- The line counts cover functions only, without imports and constants. The 191 are those a switch would delete. Nothing was deleted to prove it.
- The same evaluator wrote the runner and its checks. The review found the most serious gap within one round, so there may be more.

## Run it again

From the repository root, with Docker running, after `make setup claude trial-image`:

```sh
R=results/2026-12-30-inspect-runner
frameworks/inspect/.venv/bin/python -B $R/checks.py
frameworks/inspect/.venv/bin/python -B $R/inspect_runner.py benchmarks/trial-isolation/plan.json --output "$(mktemp -d)"
```

The checks take about four minutes, and the three gaps are reported as failed. Name a check to run it alone. Add `--ours` to run the three on our own runner. `make trials` and `make live` run those of our own runner.
