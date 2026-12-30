"""Run our model connection as a Harbor agent on the host. Scripted model only."""
import asyncio
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(ROOT / "frameworks/trials")]
import subscription  # noqa: E402
import test_live as live  # noqa: E402
from scenarios import COMMAND_SECONDS, SCENARIOS  # noqa: E402

from harbor.agents.base import BaseAgent  # noqa: E402


class Box:
    """Offer Harbor's environment through the one method that our model connection needs."""

    def __init__(self, environment, loop):
        self.environment, self.loop = environment, loop

    async def execute(self, command, seconds):
        try:
            done = await self.environment.exec(command, cwd="/work", timeout_sec=max(1, int(seconds)), user="10001:10001")
        except (RuntimeError, TimeoutError) as error:
            return dict(exit_code=None, output=str(error)[:300], cut=0, timed_out="timed out" in str(error))
        data = ((done.stdout or "") + (done.stderr or "")).encode()
        return dict(exit_code=done.return_code, output=data[:20000].decode(errors="replace"),
                    cut=max(0, len(data) - 20000), timed_out=False)

    def run(self, command, seconds):
        return asyncio.run_coroutine_threadsafe(self.execute(command, seconds), self.loop).result()


class LockedModel(BaseAgent):
    @staticmethod
    def name():
        return "locked-model"

    def version(self):
        return live.VERSION

    async def setup(self, environment):
        pass

    async def run(self, instruction, environment, context):
        name, log = instruction.split()[0], io.BytesIO()
        fake = live.FakeModel([[live.run(c)] for c in SCENARIOS[name]] + [None])
        talk = subscription.Conversation(fake.account(), {**live.MODEL, "command_seconds": COMMAND_SECONDS.get(name, 15)},
                                         "Read /input/task.md and do it.", 60, log)
        if name == "host-kill":
            async def kill():
                while b"echo begin" not in log.getvalue():
                    await asyncio.sleep(0.1)
                await asyncio.sleep(2)
                await (await asyncio.create_subprocess_shell(
                    "docker kill $(docker ps -q --filter 'name=^host-kill__.*main')", stdout=-3)).wait()
            self.killer = asyncio.ensure_future(kill())
        status = None
        try:
            status = await asyncio.to_thread(talk, Box(environment, asyncio.get_running_loop()))
        finally:
            fake.server.shutdown()
            (self.logs_dir / "talk.json").write_text(json.dumps(dict(status=status, results=fake.results() if fake.requests else [])))
