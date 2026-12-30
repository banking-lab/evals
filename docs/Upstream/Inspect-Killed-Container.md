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

Partly. The closest is the open [issue 4709](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4709), "Inspect doesn't notice when a sample's sandbox stops working", so a comment there may fit better than a new issue. [Issue 4754](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4754) is about telling a failure of Docker from one of the command.

A maintainer is assigned to issue 4709 and merged [pull request 4740](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4740) in August 2026. It recognizes a container that had already stopped. Its description doesn't mention one that is killed while a command runs, and this example still fails in 0.3.299. We found no open pull request for that part. What is left for us is a comment with this example, not a fix.

Issues and pull requests searched 2026-12-30.
