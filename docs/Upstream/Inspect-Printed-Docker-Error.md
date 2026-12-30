# Inspect AI: a command run by a solver can fake a Docker error

**Inspect AI 0.3.299. Bug. Checked 2026-12-30.**

## The ask

Don't decide from a command's own output that Docker refused to run it.

## Before

A command prints `OCI runtime exec failed: permission denied` and exits with code 126. `exec` then raises `PermissionError`, as if Docker had not started the command. The same line with exit code 125 is an ordinary result.

It depends on who called `exec`:

- **A solver, scorer or other code outside a tool**: the sample ends with an error and gets no score, unless that code catches the error. Our tryout runs its agent this way, so a tested agent could do this on purpose.
- **A tool of Inspect, such as `bash`**: not serious. The model gets a tool error and the sample is scored as usual.

## After

Both commands below return an ordinary result, and both samples are scored.

## What it improves

For benchmarks whose solver or scorer runs commands or programs of the agent:

- An agent cannot swap a failed answer for an error of the setup.
- One such sample cannot stop the whole run. Inspect ends a run at the first error unless `fail_on_error` says otherwise.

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

The decision is made in `inspect_ai/util/_sandbox/docker/failure.py`. A comment there says that it accepts only Docker's exact message. For exit code 126 it is looser: a single line on one stream that starts with `OCI runtime exec failed` and contains `permission denied` is enough. `OCI runtime exec failed: my own words, Permission Denied, haha` works too.

## Known upstream

**Open.** Partly known. [Issue 4754](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4754) says that a model can print text like Docker's and that the decision should not rest on such text. It is marked as deferred, has nobody assigned and no pull request, and wants the design agreed before one. Its fourth case is close to ours: a model's own `docker compose exec` prints "is not running". The maintainers accept that one, because it only becomes a tool error from which the model can recover.

Two things are new here. The check for exit code 126 is looser than its comment says. And outside a tool nothing recovers the sample, so the reason for accepting the risk doesn't hold there.

**Closed.** The current check came with this change:

- **Merged**: [pull request 4740](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4740), August 2026, for [issue 4709](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4709), which is still open. The authors knew that output can be malicious and kept the check narrow for that reason. They also say that outside a tool the new error ends the sample by default.

So the best first step is a comment on issue 4754 with this example, not a pull request.

The project's [security policy](https://github.com/UKGovernmentBEIS/inspect_ai/security/policy) asks for private reports of weaknesses, such as an escape from the sandbox or stolen keys. This case is not on its list, and the general problem is already public. If you see it as a weakness, write to the address in the policy instead of commenting.

Searched 2026-12-30, open and closed: "OCI runtime", "exec PermissionError 126", "permission denied sandbox exec output", "classify_exec_failure". We read the pages of the issues and of the pull request, not every linked discussion.
