# Inspect AI: processes survive a timeout on Alpine images

**Inspect AI 0.3.299. Bug. Checked 2026-12-30.**

## The ask

When a sandbox command times out, end everything that it started, also on images with BusyBox such as Alpine.

## Before

On `python:3.13-slim` nothing is left after a timeout. On `python:3.13-alpine` a background process keeps running for the rest of the trial. Inspect wraps the command in `timeout`. The GNU version ends the whole process group. The BusyBox version ends only its direct child.

## After

Both images print an empty list.

## What it improves

- A leftover process can no longer change files or use up memory during later steps of the agent.
- Results no longer depend on which base image a benchmark uses.

## Reproduce it

Save as `leak.py`:

```python
from pathlib import Path
from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.solver import solver
from inspect_ai.util import SandboxTimeoutError, sandbox

LIST = "for p in /proc/[0-9]*; do tr '\\0' ' ' < $p/cmdline 2>/dev/null; echo; done | grep '^sleep 7'"

@solver
def leak():
    async def solve(state, generate):
        try:
            await sandbox().exec(["sh", "-c", "sleep 77 & sleep 78"], timeout=2)
        except SandboxTimeoutError:
            pass
        left = await sandbox().exec(["sh", "-c", LIST])
        print(state.input_text, "still running:", left.stdout.split("\n")[:-1])
        return state
    return solve

for image in ("python:3.13-slim", "python:3.13-alpine"):
    Path("compose.yaml").write_text(
        f"services:\n  default:\n    image: {image}\n    command: sleep infinity\n    init: true\n")
    eval(Task(dataset=[Sample(input=image)], solver=leak(), sandbox=("docker", "compose.yaml")),
         model="mockllm/model", display="none")
```

```sh
uv run --no-project --python 3.13 --with inspect-ai==0.3.299 python leak.py
```

We saw:

```text
python:3.13-slim still running: []
python:3.13-alpine still running: ['sleep 77 ']
```

## Known upstream

Partly. A maintainer describes this cause in a comment on [issue 4971](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4971), which is about a test that checks nothing. The maintainer held back because no user had reported it, and asked for no pull requests until the issue is labeled `accepted`. So a comment there with this example is the most useful first step.

Nobody was found working on it. The issue has no assignee and no linked pull request. One person offered to fix the test and another the local sandbox. Neither offer covers Docker. We read the titles of all open pull requests that match "timeout" or "busybox", and of the most recent closed ones. Close, but different: [issue 6930](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6930) and [pull request 7571](https://github.com/UKGovernmentBEIS/inspect_ai/pull/7571) are about commands that keep running after a cancelled call, on any image.

Issues and pull requests searched 2026-12-30.
