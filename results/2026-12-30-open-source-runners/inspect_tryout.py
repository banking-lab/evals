"""Run our model connection on Inspect AI's Docker sandbox. Scripted model only.

Start it from the repository root as shown in README.md. The run never sees the answer key. Scoring is a
second step that reads the saved log.
"""
import asyncio
import io
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "frameworks/trials")]
import subscription  # noqa: E402
import test_live as live  # noqa: E402
from errors import ShellGone  # noqa: E402
from scenarios import COMMAND_SECONDS, KEY, SCENARIOS  # noqa: E402

from inspect_ai import Task, eval, score  # noqa: E402
from inspect_ai.dataset import Sample  # noqa: E402
from inspect_ai.scorer import CORRECT, INCORRECT, NOANSWER, Score, accuracy, scorer  # noqa: E402
from inspect_ai.solver import solver  # noqa: E402
from inspect_ai.util import OutputLimitExceededError, SandboxTimeoutError, sandbox, store  # noqa: E402

os.environ["IMG"] = live.IMAGE


async def docker(*args):
    process = await asyncio.create_subprocess_exec("docker", *args, stdout=asyncio.subprocess.PIPE)
    return (await process.communicate())[0].decode().strip()


class Box:
    """Offer Inspect's sandbox through the one method that our model connection needs."""

    def __init__(self, agent, loop):
        self.agent, self.loop = agent, loop

    async def execute(self, command, seconds):
        def result(code, text, timed_out=False, cut=0):
            data = (text or "").encode()
            return dict(exit_code=code, output=data[:20000].decode(errors="replace"), timed_out=timed_out,
                        cut=max(cut, len(data) - 20000, 0))
        try:
            done = await self.agent.exec(["sh", "-c", command], cwd="/work", user="10001:10001", timeout=max(1, int(seconds)),
                                         timeout_retry=False)
            return result(done.returncode, done.stdout + done.stderr)
        except SandboxTimeoutError as error:
            if error.reason != "command":
                raise
            return result(None, error.truncated_output, timed_out=True)
        except OutputLimitExceededError as error:
            return result(None, error.truncated_output, cut=1)

    def run(self, command, seconds):
        try:
            return asyncio.run_coroutine_threadsafe(self.execute(command, seconds), self.loop).result()
        except Exception as error:
            raise ShellGone(f"{type(error).__name__}: {error}"[:300]) from error


@solver
def locked_model():
    async def solve(state, generate):
        name, log = state.sample_id, io.BytesIO()
        fake = live.FakeModel([[live.run(c)] for c in SCENARIOS[name]] + [None])
        talk = subscription.Conversation(fake.account(), {**live.MODEL, "command_seconds": COMMAND_SECONDS.get(name, 15)},
                                         "Read /input/task.md and do it.", 60, log)
        agent, keeper = sandbox("agent"), sandbox("keeper")
        container = (await agent.connection()).container
        if name == "host-kill":
            async def kill():
                while b"echo begin" not in log.getvalue():
                    await asyncio.sleep(0.1)
                await asyncio.sleep(2)
                await docker("kill", container)
            killer = asyncio.ensure_future(kill())  # noqa: F841
        try:
            status = await asyncio.to_thread(talk, Box(agent, asyncio.get_running_loop()))
        except Exception as error:
            status = f"invalid: {error}"
        finally:
            fake.server.shutdown()
        # End the agent's container first, so nothing of the agent runs while the workspace is read.
        # A container that is already gone was stopped from the host. Inspect does not always report that.
        if await docker("inspect", "--format={{.State.Running}}", container) == "true":
            await docker("kill", container)
        else:
            status = "invalid: the container was gone"
        files = {}
        for part in ("answer.json", "late"):
            try:
                files[part] = await keeper.read_file(f"/work/{part}", user="10001:10001")
            except (OSError, UnicodeDecodeError) as error:
                files[part] = None
                store().set(f"{part}-error", type(error).__name__)
        log_text = log.getvalue().decode()
        for item, value in dict(status=status, files=files, transcript=log_text, results=fake.results() if fake.requests else [],
                                token_leaked=live.TOKEN in log_text).items():
            store().set(item, value)
        return state
    return solve


@scorer(metrics=[accuracy()])
def label():
    async def grade(state, target):
        status = state.store.get("status")
        if status != "completed":
            return Score(value=NOANSWER, explanation=status)
        try:
            found = json.loads(state.store.get("files")["answer.json"])["label"]
        except (TypeError, ValueError, KeyError):
            return Score(value=INCORRECT, explanation="no readable answer")
        return Score(value=CORRECT if found == KEY["expected"] else INCORRECT, answer=found, explanation="label")
    return grade


if __name__ == "__main__":
    started = time.monotonic()
    folder = sys.argv[1]
    names = sys.argv[2:] or list(SCENARIOS)
    samples = [Sample(id=n, input="scripted", files={"keeper:/input/task.md": "Say hello.\n"}) for n in names]
    run, = eval(Task(dataset=samples, solver=locked_model(), sandbox=("docker", str(HERE / "compose.yaml"))),
                model="mockllm/model", log_dir=folder, display="none", max_samples=4, max_sandboxes=4, fail_on_error=False)
    if run.status != "success":
        raise SystemExit(f"{run.status} {run.error and run.error.message}")
    raw = json.dumps([s.store for s in run.samples]) + run.model_dump_json()
    print("key in the run's log:", KEY["canary"] in raw, "| seconds:", round(time.monotonic() - started, 1))
    graded = score(run, label(), display="none")
    for s in sorted(graded.samples, key=lambda s: names.index(s.id)):
        one = s.scores["label"] if s.scores else None
        print(f"{s.id:16} {one and one.value} {one and (one.answer or one.explanation)!r:32} status={s.store.get('status')} "
              f"left={s.store.get('files')} token={s.store.get('token_leaked')} error={s.error and s.error.message[:200]}")
        if s.id == "look-around":
            print(json.loads(s.store["results"][0])[0]["text"] if s.store["results"][0].startswith("[") else s.store["results"][0])
