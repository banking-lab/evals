"""Run the trials of a plan in containers that Inspect AI starts and removes.

A trial of a second way to run the same plans. frameworks/trials/runner.py stays the one in use. Plans, pinned
Brain files, the model connection, the check of the container, collecting files and the records are its own.
"""
import asyncio
import importlib.metadata
import json
import os
import secrets
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "frameworks/trials"))
import runner  # noqa: E402
from errors import RunnerFault, ShellGone  # noqa: E402
from runner import AGENT, LABEL, STAGER  # noqa: E402

from inspect_ai import Task, eval  # noqa: E402
from inspect_ai.dataset import Sample  # noqa: E402
from inspect_ai.solver import solver  # noqa: E402
from inspect_ai.util import SandboxUnavailableError, sandbox  # noqa: E402

LIVE = ["python", "-I", "-B", "/input/once.py"]
SPARE = 15  # Seconds that a command's reply may take beyond its own limit.
CHUNK = 1 << 16  # Inspect cuts output silently and drops whole reads of up to this size (its issue 6158), so allow one more.


def compose(image, limits, room, run_id):
    """Describe the same two containers as runner.py: a keeper that holds the storage, and the candidate."""
    def service(access, **extra):
        return dict(
            image=image, init=True, entrypoint=["sleep", "infinity"], pull_policy="never", hostname="trial",
            user=STAGER,  # Commands run as AGENT, so they cannot stop the container.
            working_dir="/work", environment=dict(HOME="/work", TMPDIR="/work"), labels={LABEL: run_id},
            network_mode="none", read_only=True, cap_drop=["ALL"], ipc="none", security_opt=["no-new-privileges"],
            pids_limit=128, mem_limit=f"{limits['memory_mb']}m", memswap_limit=f"{limits['memory_mb']}m",
            logging=dict(driver="none"), ulimits=dict(core=0, msgqueue=0), dns=["127.0.0.1"], dns_search=["."],
            stop_grace_period="0s",
            volumes=[dict(type="volume", source="input", target="/input", read_only=access, volume=dict(nocopy=True)),
                     dict(type="volume", source="work", target="/work", volume=dict(nocopy=True))], **extra)

    def memory(options):
        return dict(driver="local", labels={LABEL: run_id}, driver_opts=dict(
            type="tmpfs", device="tmpfs", o=f"nosuid,nodev,noexec,{options}"))
    return {
        # Inspect refuses memory-only volumes without this. See docs/Upstream/Inspect-Memory-Volume.md.
        "x-inspect_docker_sandbox": dict(unsafe_allow_writable_host_mounts=True),
        "services": dict(keeper=service(False, **{"x-default": True}), candidate=service(True, depends_on=["keeper"])),
        "volumes": dict(input=memory(f"size={room}m,uid=10000,gid=10000,mode=0755"),
                        work=memory(f"size={limits['workspace_mb']}m,uid=10001,gid=10001,mode=0700"))}


def verify_config(container, volumes):
    """Apply the check of runner.py. Only the main program's user differs, on purpose."""
    try:
        runner.verify_config(container, volumes)
    except RunnerFault as error:
        if str(error) != "Unsafe container settings: user":
            raise
    if runner.docker("inspect", "--format={{.Config.User}}", container).decode().strip() != STAGER:
        raise RunnerFault("Unsafe container settings: user")


class Box:
    """Pass the model's commands to the container. The model connection calls run from its own thread."""

    def __init__(self, place, limits, loop):
        self.place, self.room, self.loop, self.overflow = place, limits["output_kb"] << 10, loop, False

    def run(self, command, seconds):
        request = json.dumps(dict(command=command, seconds=seconds))
        try:
            done = asyncio.run_coroutine_threadsafe(asyncio.wait_for(
                self.place.exec(LIVE, input=request, cwd="/", user=AGENT), seconds + SPARE), self.loop).result()
            if done.returncode < 0:
                raise RunnerFault("Docker closed the connection to a running container")
            self.room -= len(done.stdout)
            self.overflow = self.room < 0
            if self.overflow:
                raise ShellGone("too much output")
            return json.loads(done.stdout)
        except (TimeoutError, ValueError, SandboxUnavailableError) as error:
            raise ShellGone(f"no readable reply: {error!r}"[:300]) from error


async def run_live(place, limits, talk):
    box = Box(place, limits, asyncio.get_running_loop())
    status = await asyncio.to_thread(talk, box)
    if status == "shell_gone":
        status = "output_limit" if box.overflow else "agent_error"
    return dict(status=status, exit_code=None)


async def run_command(place, limits, command):
    """Run a scripted agent. The caller ends its container, so an agent cannot dodge its time limit."""
    try:
        done = await asyncio.wait_for(place.exec(command, cwd="/work", user=AGENT), limits["seconds"])
    except TimeoutError:
        return dict(status="timeout", exit_code=None)
    except SandboxUnavailableError:
        return dict(status="agent_error", exit_code=137)  # The caller finds out who stopped the container.
    if done.returncode < 0:
        raise RunnerFault("Docker closed the connection to a running container")
    out, err = done.stdout.encode(), done.stderr.encode()
    room = limits["output_kb"] << 10
    if len(out) + len(err) > room:
        return dict(status="output_limit", exit_code=None, stdout=out[:room], stderr=err[:room - len(out[:room])])
    return dict(status="agent_error" if done.returncode else "completed", exit_code=done.returncode, stdout=out, stderr=err)


@solver
def trial(command, payload, limits, talk, found):
    async def solve(state, generate):
        keeper, place = sandbox("keeper"), sandbox("candidate")
        names = [(await box.connection()).container for box in (keeper, place)]
        project = names[1].removesuffix("-candidate-1")
        done = await keeper.exec(["tar", "-x", "-f", "-", "-C", "/input"], input=payload, cwd="/")
        if not done.success:
            raise RunnerFault(f"The inputs could not be staged: {done.stderr}")
        volumes = {name: f"{project}_{name}" for name in ("input", "work")}
        await asyncio.to_thread(verify_config, names[1], volumes)
        since = time.time()
        result = await (run_live(place, limits, talk) if talk else run_command(place, limits, command))
        result["agent_seconds"] = round(time.time() - since, 3)
        # Inspect does not always notice a container that was stopped. See docs/Upstream/Inspect-Killed-Container.md.
        await asyncio.to_thread(runner.refuse_host_kill, names[1], since)
        final = await asyncio.to_thread(runner.state, names[1])
        if final["Running"]:
            await asyncio.to_thread(runner.docker, "kill", names[1])  # Nothing of the agent runs from here on.
        elif result["status"] in ("completed", "agent_error"):
            result.update(status="memory_limit" if final["OOMKilled"] else "agent_error")
        result["artifacts"], result["rejected"], result["workspace"] = await asyncio.to_thread(
            runner.collect, names[0], limits)
        found.append(result)
        return state
    return solve


def run_container(image, command, files, limits, run_id, talk=None):
    """Do what runner.run_container does. Raise RunnerFault for anything but the candidate."""
    if talk:
        files = {**files, "once.py": (HERE / "once.py").read_bytes()}
    room = (sum(-(-len(data) // 4096) * 4096 for data in files.values()) >> 20) + 2
    started, found = time.monotonic(), []
    with tempfile.TemporaryDirectory(prefix="trial-inspect-") as folder:
        # Inspect reads these from the environment. Its logs repeat what the model wrote, so they are not kept.
        os.environ.update(runner.docker_env(), INSPECT_TRACE_FILE=str(Path(folder) / "trace.log"),
                          INSPECT_SANDBOX_MAX_EXEC_OUTPUT_SIZE=str((limits["output_kb"] << 10) + CHUNK))
        setup = Path(folder) / "compose.yaml"
        setup.write_text(json.dumps(compose(image, limits, room, run_id)))
        log, = eval(Task(name=f"trial-{secrets.token_hex(4)}", dataset=[Sample(input="trial")], sandbox=("docker", str(setup)),
                         solver=trial(command, runner.archive(files), limits, talk, found)),
                    model="mockllm/model", log_dir=folder, display="none", log_level="error")
    if log.status == "cancelled":
        raise KeyboardInterrupt
    if log.status != "success" or not found:
        raise RunnerFault(f"Inspect: {log.error.message if log.error else log.status}")
    return dict(found[0], total_seconds=round(time.monotonic() - started, 3))


def install():
    """Let every function of runner.py use the containers of this file, and say so in the manifest."""
    revision = runner.revision
    runner.run_container = run_container
    runner.revision = lambda: dict(revision(), runner=f"inspect-ai {importlib.metadata.version('inspect-ai')}")


if __name__ == "__main__":
    install()
    sys.exit(runner.main())
