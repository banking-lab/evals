# Inspect AI: a command can print a fake Docker error and end its sample

**Inspect AI 0.3.299. Bug. Checked 2026-12-30.**

## The ask

Don't decide from a command's own output that Docker refused to run it.

## Before

A command prints `OCI runtime exec failed: permission denied` and exits with code 126. `exec` then raises `PermissionError`, as if Docker had not started the command. If the solver doesn't catch it, the sample ends with an error and gets no score. A tested agent can do this on purpose. The same line with exit code 125 is an ordinary result.

## After

Both commands below return an ordinary result, and both samples are scored.

## What it improves

- An agent cannot swap a failed answer for an error of the setup. Errors are often left out of a score or run again.
- One such sample cannot stop the whole run. By default, Inspect ends a run at the first error.

## Reproduce it

Save as `printed.py`:

```python
from pathlib import Path
from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.scorer import match
from inspect_ai.solver import solver
from inspect_ai.util import sandbox

Path("compose.yaml").write_text(
    "services:\n  default:\n    image: python:3.13-slim\n    command: sleep infinity\n    init: true\n")

@solver
def agent():
    async def solve(state, generate):
        done = await sandbox().exec(["sh", "-c", state.input_text])
        print("exit code", done.returncode, repr(done.stdout))
        return state
    return solve

for code in (125, 126):
    command = f"echo 'OCI runtime exec failed: permission denied'; exit {code}"
    log, = eval(Task(dataset=[Sample(input=command, target="right")], solver=agent(), scorer=match(),
                     sandbox=("docker", "compose.yaml")), model="mockllm/model", display="none")
    print(code, "->", log.status, "scored:", bool(log.results and log.results.completed_samples))
```

```sh
uv run --no-project --python 3.13 --with inspect-ai==0.3.299 python printed.py
```

We saw:

```text
exit code 125 'OCI runtime exec failed: permission denied\n'
125 -> success scored: True
126 -> error scored: False
```

The decision is made in `inspect_ai/util/_sandbox/docker/failure.py`. Its text says that a model can produce similar output, and it accepts only the exact form of Docker's messages. A command can print that exact form.

## Known upstream

**Open.** Partly known. [Issue 4754](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4754) says that a model can print text like Docker's and that the decision should not rest on such text. It is marked as deferred, has nobody assigned and no pull request, and wants the design agreed before one. The four cases it lists don't include this one. What is new here is that a command can do it on purpose and lose its sample's score.

**Closed.** The current check came with this change:

- **Merged**: [pull request 4740](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4740), August 2026, for [issue 4709](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4709), which is still open. The author kept the check narrow, so that ordinary output of a model is not mistaken for Docker's. The discussion doesn't mention a command that copies the exact message.

So the best first step is a comment on issue 4754 with this example, not a pull request.

The project's [security policy](https://github.com/UKGovernmentBEIS/inspect_ai/security/policy) asks for private reports of weaknesses, such as an escape from the sandbox or stolen keys. This case is not on its list, and the general problem is already public. If you see it as a weakness, write to the address in the policy instead of commenting.

Searched 2026-12-30, open and closed: "OCI runtime", "exec PermissionError 126", "permission denied sandbox exec output", "classify_exec_failure". We read the pages of the issues and of the pull request, not every linked discussion.
