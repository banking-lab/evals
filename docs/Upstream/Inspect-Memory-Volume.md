# Inspect AI: memory-only volumes need an "unsafe" switch

**Inspect AI 0.3.299. Missing feature. Checked 2026-12-30.**

## The ask

Accept a named Docker volume that lives only in memory (`type: tmpfs`, `device: tmpfs`) without `unsafe_allow_writable_host_mounts`.

## Before

Inspect refuses to start. It rejects every named volume with driver options, because such options can point to a folder of the host. A tmpfs volume cannot. The only way on is a switch that turns the protection off for the whole Compose file, including mounts that really do reach the host.

## After

The volume is accepted. A volume whose options point to a host folder is still refused.

## What it improves

- Two containers can share a workspace that has a size limit and leaves nothing on disk. We use that to stop the agent's container and then read its files from a second one.
- Nobody has to switch off a real protection to get a safer setup.

## Reproduce it

Save as `compose.yaml`:

```yaml
services:
  default:
    image: python:3.13-slim
    command: sleep infinity
    volumes: ["work:/work"]
volumes:
  work:
    driver: local
    driver_opts: {type: tmpfs, device: tmpfs, o: "size=4m"}
```

Save as `volume.py`:

```python
from inspect_ai import Task, eval
from inspect_ai.dataset import Sample

log, = eval(Task(dataset=[Sample(input="x")], sandbox=("docker", "compose.yaml")),
            model="mockllm/model", display="none")
print(log.status, log.error.message[:120] if log.error else "")
```

```sh
uv run --no-project --python 3.13 --with inspect-ai==0.3.299 python volume.py
```

We saw:

```text
error Docker service 'default' mount 'work -> /work' is not permitted: volume host access cannot be verified. For writable bin
```

The check is in `_validate_service_mounts` in `inspect_ai/util/_sandbox/docker/mounts.py`.

## Known upstream

**Open.** Not found. [Pull request 7517](https://github.com/UKGovernmentBEIS/inspect_ai/pull/7517) changes the same check to refuse Docker's control socket. Its description doesn't mention tmpfs or named volumes. A fix of ours would touch the same code, so mention it.

**Closed.** Nobody asked for this, and nobody refused it:

- **Merged**: [pull request 5830](https://github.com/UKGovernmentBEIS/inspect_ai/pull/5830) introduced the check. The refusal is deliberate: the [documentation](https://inspect.aisi.org.uk/sandboxing.html) names volumes with driver options among those that need the switch. It is only broader than it has to be, because a tmpfs volume cannot reach the host. Ask for that exception.
- **Declined**: [issue 6763](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6763) asked for more checks of the same kind. The maintainer doesn't want the Docker provider to keep up with every Docker setting. We ask for one refusal less, but expect that answer.

Start with an issue, because the project's bot closes pull requests without an accepted one.

Searched 2026-12-30, open and closed: "tmpfs", "driver_opts", "named volume", "compose volume mount", "unsafe_allow_writable_host_mounts".
