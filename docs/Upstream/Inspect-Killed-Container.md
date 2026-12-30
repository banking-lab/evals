# Inspect AI: a killed container looks like a failed command

**Inspect AI 0.3.299. Bug. Checked 2026-12-30.**

## The ask

When the container is stopped from outside while a command runs, raise `SandboxUnavailableError` instead of returning an ordinary result.

## Before

`exec` returns exit code 137, as if the command itself had been killed. Inspect has a check for a dead container. The code runs it only when the command printed nothing, so one line of output is enough to skip it. For a silent command the check works only sometimes. We did not find out why.

## After

Both commands below end with `SandboxUnavailableError`.

## What it improves

- A trial that was cut off by the host counts as an error of the setup, not as an answer of the agent. In our tryout such a trial would have been graded as completed.
- People who read scores don't need their own check of the container.

## Reproduce it

Save as `killed.py`:

```python
import asyncio
from pathlib import Path
from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.solver import solver
from inspect_ai.util import sandbox

Path("compose.yaml").write_text(
    "services:\n  default:\n    image: python:3.13-slim\n    command: sleep infinity\n    init: true\n")

@solver
def killed():
    async def solve(state, generate):
        name = (await sandbox().connection()).container
        async def kill():
            await asyncio.sleep(3)
            await (await asyncio.create_subprocess_exec("docker", "kill", name)).wait()
        task = asyncio.create_task(kill())
        try:
            done = await sandbox().exec(["sh", "-c", state.input_text])
            print(repr(state.input_text), "-> exit code", done.returncode, repr(done.stdout))
        except Exception as error:
            print(repr(state.input_text), "->", type(error).__name__)
        await task
        return state
    return solve

samples = [Sample(input="echo started; sleep 20"), Sample(input="sleep 20")]
eval(Task(dataset=samples, solver=killed(), sandbox=("docker", "compose.yaml")),
     model="mockllm/model", display="none")
```

```sh
uv run --no-project --python 3.13 --with inspect-ai==0.3.299 python killed.py
```

The two lines can come in either order. We saw:

```text
'echo started; sleep 20' -> exit code 137 'started\n'
'sleep 20' -> exit code 137 ''
```

The first line was the same in all 18 runs. The second varied: 137 in 16 runs and `SandboxUnavailableError` in 2. So report the command with output first.

The check is near the end of `exec` in `inspect_ai/util/_sandbox/docker/docker.py`.

## Known upstream

**Open.** Partly known. The closest is [issue 4709](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4709), "Inspect doesn't notice when a sample's sandbox stops working". A maintainer is assigned. [Issue 4754](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4754) is about telling a failure of Docker from one of the command. We found no open pull request for our case.

**Closed.** Nobody refused this. The maintainers handled the silent case and left out the one with output:

- **Merged**: [pull request 4957](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4957), August 2026, added the check that we describe. It looks at the container after an exit code above 128 without output. A comment in the code assumes that a dying container leaves no output. Our example shows that a single line is enough to miss the dead container.
- **Merged**: [pull request 4740](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4740), August 2026, a first part of issue 4709. It recognizes a container that had already stopped.
- **Fixed**: [issue 5894](https://github.com/UKGovernmentBEIS/inspect_ai/issues/5894) and [pull request 6308](https://github.com/UKGovernmentBEIS/inspect_ai/pull/6308) separate a slow command from a sandbox that doesn't answer. The issue doesn't mention a killed container. By its description, the pull request counts exit code 137 as a timeout only at or after the deadline. An early one stays an ordinary failure. It can also mean that only the command was killed, so don't ask to treat every 137 as an error.
- **Moved**: [issue 6011](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6011) is the same trap on Kubernetes, where a trial went on in a new, empty container. The maintainers agreed that the sandbox provider must keep raising the error. For Docker, that provider is part of Inspect.

What is left for us is a comment on issue 4709 with this example, not a fix. Ask to look at the container also when the command had printed something.

Searched 2026-12-30, open and closed: "sandbox unavailable", "container killed", "container stopped exec", "137", "docker container", "container dies".
