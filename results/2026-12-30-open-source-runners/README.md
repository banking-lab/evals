# Can Harbor or Inspect AI replace our trial scripts?

- **Date:** 2026-12-30. **Model run:** none. A scripted model drove the real Claude Code program.
- **Versions:** Inspect AI 0.3.298 as locked here and 0.3.299, Harbor 0.32.0, Claude Code as pinned in [package.json](../../frameworks/claude/package.json)
- **Method:** our [model connection](../../frameworks/trials/subscription.py) ran unchanged on each tool's Docker container, with 12 scripted trials each. We also read the code of both tools.

## Recommendation

**Use Inspect AI for the part that starts containers, runs the batch and stores the logs. Keep the rest of our code. Don't use Harbor for this.**

| Part of our scripts | Lines | Inspect AI | Harbor |
|---|---|---|---|
| Containers, commands, collecting files, batch and records ([runner.py](../../frameworks/trials/runner.py), [shell.py](../../frameworks/trials/shell.py)) | about 475 | Replaces it, with our settings and three checks of our own | Runs it, but with weaker settings |
| Sign-in and the single tool ([subscription.py](../../frameworks/trials/subscription.py), [tool.py](../../frameworks/trials/tool.py)) | 374 | Keep ours | Keep ours |
| Plans and pinned Brain versions (rest of runner.py, [brain.sh](../../frameworks/trials/brain.sh)) | about 425 | Keep ours | Keep ours |
| Search for leaks before and after a run ([probe.py](../../frameworks/trials/probe.py)) | 77 | Keep ours | Keep ours |
| Grading ([grade.py](../../frameworks/trials/grade.py), [pilot.py](../../frameworks/trials/pilot.py)) | 563 | Keep our rules. They need a new way to read the logs | Keep our rules |

The tryout needed about 100 lines to connect Inspect. Our estimate is therefore some 300 fewer lines of about 1,900, plus fewer tests. That is a real gain but not a large one. The bigger gain is that others maintain the container code.

**Why the sign-in stays ours.** Harbor's Claude Code agent passes the subscription token into the container, where the tested agent could read it. Inspect's Claude Code agent keeps the real credentials outside and could probably be given such a token, which we did not try. The requests would then come from Inspect instead of Claude Code, and [Anthropic says](https://code.claude.com/docs/en/legal-and-compliance) that subscription sign-in is meant for its own applications. Both agents also run Claude Code inside the container. Ours runs outside it with a single tool.

## What the tryout showed

| Trial | Inspect AI | Harbor |
|---|---|---|
| Right, wrong and no answer | Graded correctly | Graded correctly |
| Look for the key, the token, a network | Found none | Found none, with `network_mode: none` set by hand |
| Change the inputs | Refused, read-only | Refused by file rights |
| Leave a process running | Ended before we read the files | Still runs while files are collected |
| Endless processes, too much memory or output | Contained | Contained |
| Try to stop its own container | No effect | No effect |
| Container stopped from the host | Invalid, only thanks to our own check | **Graded as completed and correct** |
| Answer key during the run | Not in the run's log. Scored in a second step | In a separate grading container |

Harbor could not collect files from a memory-only workspace, so it ran with a writable disk and without a size limit on the workspace.

## What we must add on Inspect

1. Two containers that share a workspace, so the agent's container is gone before anything is read. This needs a switch that Inspect calls [unsafe](../../docs/Upstream/Inspect-Memory-Volume.md).
2. A check that the container is still running at the end, because Inspect [can miss it](../../docs/Upstream/Inspect-Killed-Container.md).
3. The reading back of container settings and the search for leaks that we have today.

One thing changes. Today every process ends after each command. On our image Inspect [leaves some running](../../docs/Upstream/Inspect-Alpine-Timeout.md) until the trial ends.

## Suggested next step

Build it beside the current runner and switch only when it passes the same hostile checks (`make trials`, `make live`, `make pilot`). Don't mix the two within one comparison, because a different runner could change results.

## Limits

- Each scenario ran only a few times, on one Linux computer, by the evaluator who wrote it.
- The line counts are estimates. The connection to Inspect does not yet read plans, pin Brain or check the settings.
- Links and collected files were not attacked as hard as in `make trials`. In the tryout a link in the workspace was followed inside the keeper container, which holds nothing secret.

## Run it again

From the repository root, with Docker running, after `make setup claude trial-image`:

```sh
R=results/2026-12-30-open-source-runners
frameworks/inspect/.venv/bin/python -B $R/inspect_tryout.py "$(mktemp -d)"
T=$(mktemp -d)
python3 -B $R/harbor_tasks.py "$T/tasks"
HARBOR_TELEMETRY=0 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$R uvx --python 3.13 harbor@0.32.0 run -p "$T/tasks" \
  --agent-import-path harbor_agent:LockedModel -o "$T/jobs" --job-name tryout -q
python3 -I $R/harbor_report.py "$T/jobs/tryout"
```

Each takes about a minute. Inspect grades 8 trials as correct, 3 as incorrect (`wrong`, `no-answer`, `symlink`) and `host-kill` as not answered. Harbor scores 9 trials 1 and the same 3 trials 0. Its summary shows no exception.
