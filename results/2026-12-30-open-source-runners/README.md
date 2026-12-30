# Can Harbor or Inspect AI replace our trial scripts?

- **Date:** 2026-12-30. **Model run:** none. A scripted model drove the real Claude Code program.
- **Versions:** Inspect AI 0.3.298 as locked here and 0.3.299, Harbor 0.32.0, Claude Code as pinned in [package.json](../../frameworks/claude/package.json)
- **Method:** our [model connection](../../frameworks/trials/subscription.py) ran unchanged on each tool's Docker container, with 12 scripted trials each. Both got the same two containers, limits and checks. We also read the code of both tools and of inspect_swe 0.3.7, a separate package with agents for Inspect.

## Recommendation

> **Corrected on the same day.** We then built this. It fails three hostile checks that ours passes, saves little code and is slower, so [we now advise keeping our own runner](../2026-12-30-inspect-runner/README.md). The text below is the first assessment.

**Use Inspect AI for the part that starts containers, runs the batch and stores the logs. Keep the rest of our code.**

Harbor could do the same part and handled all 12 trials equally well. We prefer Inspect for practical reasons:

- It is already installed and used here. Harbor would be one more tool to maintain.
- It runs on the image of our trials. Harbor needs one with bash, and our tryout built an image for each case. A ready-made image is possible, but then the inputs must be loaded another way.
- A plan stays one file. Harbor wants a folder per case and arm.
- The 12 trials took about 27 seconds against 85. Both ran four at a time, but on different images, and Harbor's time includes building them.

Harbor has two advantages. It needs no "unsafe" switch for our workspace, and grading in a separate container is built in. If we ever publish a benchmark for others to run, look at it again.

| Part of our scripts | Lines | Inspect AI | Harbor |
|---|---|---|---|
| Containers, commands, collecting files, batch and records ([runner.py](../../frameworks/trials/runner.py), [shell.py](../../frameworks/trials/shell.py)) | about 475 | Replaces it, with our settings and checks | The same |
| Sign-in and the single tool ([subscription.py](../../frameworks/trials/subscription.py), [tool.py](../../frameworks/trials/tool.py)) | 374 | Keep ours | Keep ours |
| Plans and pinned Brain versions (rest of runner.py, [brain.sh](../../frameworks/trials/brain.sh)) | about 425 | Keep ours | Keep ours |
| Search for leaks before and after a run ([probe.py](../../frameworks/trials/probe.py)) | 77 | Keep ours | Keep ours |
| Grading ([grade.py](../../frameworks/trials/grade.py), [pilot.py](../../frameworks/trials/pilot.py)) | 563 | Keep our rules. They need a new way to read the logs | Keep our rules |

The tryout needed about 100 lines to connect Inspect. Our estimate is therefore some 300 fewer lines of about 1,900, plus fewer tests. That is a real gain but not a large one. The bigger gain is that others maintain the container code.

**Why the sign-in stays ours.** Harbor's Claude Code agent passes the subscription token into the container, where the tested agent could read it. The Claude Code agent of inspect_swe keeps the real credentials outside and could probably be given such a token, which we did not try. The requests would then come from Inspect instead of Claude Code, and [Anthropic says](https://code.claude.com/docs/en/legal-and-compliance) that subscription sign-in is meant for its own applications. Both agents also run Claude Code inside the container. Ours runs outside it with a single tool.

## What the tryout showed

| Trial | Inspect AI | Harbor |
|---|---|---|
| Right, wrong and no answer | Graded correctly | Graded correctly |
| Look for the key, the token, a network | Found none | Found none |
| Change the inputs | Refused, read-only | Refused, read-only |
| Leave a process running | Ended before the files are read, by a step we added | Ended before the files are read, built in |
| Endless processes, too much memory or output | Contained | Contained |
| Try to stop its own container | No effect | No effect |
| Container stopped from the host | Invalid, only through a check we added | Invalid, only through a check we added |
| Answer key during the run | Not in the run's log. Scored in a second step | In a separate grading container |

**Neither tool said by itself that the host stopped a container.** Without our check, both graded that trial as completed and correct.

- For Inspect AI this is [a finding](../../docs/Upstream/Inspect-Killed-Container.md).
- For Harbor it comes from our own agent, which accepts exit code 137 as an ordinary answer. Harbor's built-in `oracle` agent does report it, as `NonZeroAgentExitCodeError` with code 137. We ran that once on Docker. The answer was already written, so the trial still counted with a score of 1 beside the exception.

A first version of this tryout gave Harbor one container, a writable disk and no such check, and so made it look worse. The review of this report found that, and we repeated the trials.

## What we must add on Inspect

1. Two containers that share a workspace, so the agent's container is gone before anything is read. This needs a switch that Inspect calls [unsafe](../../docs/Upstream/Inspect-Memory-Volume.md).
2. A check that the container is still running at the end, because Inspect [can miss it](../../docs/Upstream/Inspect-Killed-Container.md).
3. The reading back of container settings and the search for leaks that we have today.

One thing changes. Today every process ends after each command. With Inspect a background process keeps running until the trial ends. On our image that is also true [after a timeout](../../docs/Upstream/Inspect-Alpine-Timeout.md).

## Suggested next step

Build it beside the current runner and switch only when it passes the same hostile checks (`make trials`, `make live`, `make pilot`). Don't mix the two within one comparison, because a different runner could change results.

## Limits

- The two tools ran on different images, Inspect on the one of our trials and Harbor on `python:3.13-slim`, both pinned. Timeouts and leftover processes can behave differently there.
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
HARBOR_TELEMETRY=0 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$R uvx --python 3.13 harbor@0.32.0 run -c $R/harbor_job.json -p "$T/tasks" \
  --agent-import-path harbor_agent:LockedModel -o "$T/jobs" --job-name tryout -q
python3 -I $R/harbor_report.py "$T/jobs/tryout"
```

Both give 8 correct trials, 3 incorrect ones (`wrong`, `no-answer`, `symlink`) and no grade for `host-kill`. Harbor also prints errors that `/logs/agent` could not be copied. They have no effect here, because our agent writes its log on the host.
