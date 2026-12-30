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

**Open.** Partly known. [Issue 4971](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4971) is about the test for this, which checks nothing. In a comment a maintainer names this cause, held back because no user had reported it, and asked for no pull requests until the issue is labeled `accepted`. It has no assignee and no linked pull request. One person offered to fix the test and another the local sandbox. Neither offer covers Docker. [Issue 6930](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6930) and [pull request 7571](https://github.com/UKGovernmentBEIS/inspect_ai/pull/7571) are about cancelled calls, on any image.

**Closed.** It was closed as fixed, but this example still fails:

- **Fixed**: [issue 1585](https://github.com/UKGovernmentBEIS/inspect_ai/issues/1585) and [issue 1357](https://github.com/UKGovernmentBEIS/inspect_ai/issues/1357), in early 2025. In April 2026 a maintainer wrote in the second that its fix had not been right.
- **Fixed**: [issue 2779](https://github.com/UKGovernmentBEIS/inspect_ai/issues/2779), by [pull request 3663](https://github.com/UKGovernmentBEIS/inspect_ai/pull/3663) in April 2026. The pull request says that child processes end too and that its test passes on Alpine. That is the test that checks nothing. In the issue a maintainer asks people to reopen it if processes still leak on a current release.
- **Declined**: [pull request 4998](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4998) repaired the test and marked Alpine as a known failure. The maintainer calls the leak on Alpine a real bug that must be fixed and not hidden, and wants the approach agreed in issue 4971 first.
- **Declined**: [pull request 7033](https://github.com/UKGovernmentBEIS/inspect_ai/pull/7033) cleaned up after cancelled calls. The maintainer wants the design agreed first.

So the best first step is a comment on issue 4971 with this example, which also names issue 2779. Don't send a pull request. The project's bot closes those without an accepted issue, such as [5979](https://github.com/UKGovernmentBEIS/inspect_ai/pull/5979).

Searched 2026-12-30, open and closed: "busybox", "alpine", "sandbox timeout", "timeout process still running".
