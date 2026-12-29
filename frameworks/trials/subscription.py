"""Let a model on a Claude subscription work in an isolated container.

Claude Code runs on the host with every built-in tool turned off. The model gets one tool, which
passes commands to the runner, and the runner passes them to the container. The container has no
network. The token stays on the host.

Nothing here trusts the settings that were sent. Claude Code reports which tools it offers before the
model starts, and a trial ends at once if that is anything but the one tool.
"""
import json
import os
import queue
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from errors import PlanError, RunnerFault, ShellGone

HERE = Path(__file__).resolve().parent
PROGRAM = HERE.parent / "claude/node_modules/.bin/claude"
SOURCE = "EVALS_CLAUDE_TOKEN"  # Its own name, so that it never replaces the sign-in of the session that runs this.
TOKEN_NAME = "CLAUDE_CODE_OAUTH_TOKEN"  # What Claude Code reads.
SERVER, TOOL = "box", "mcp__box__run"
SETTINGS = {"id", "effort", "claude_code", "max_turns", "command_seconds"}
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
MANAGED = ("/etc/claude-code", "/Library/Application Support/ClaudeCode")  # These load whatever the flags say.
PATIENCE = 60  # Seconds without the start of an answer that count as a fault of the API, not of the model.
MAX_LOG = 32 << 20  # Bytes that one trial may write to its log.
# Needed on a machine that reaches the internet through a proxy. They never enter the container.
PROXY = ("HTTPS_PROXY", "https_proxy", "NO_PROXY", "no_proxy", "NODE_EXTRA_CA_CERTS", "SSL_CERT_FILE")
SYSTEM = """You work alone in an isolated Linux container without network access. Use the run tool to \
read files, run programs and write results. /input is read-only. /work is your workspace and starts empty. \
Python 3.13 and BusyBox tools are installed. Nobody can answer questions, so finish the task yourself and \
then stop."""


@dataclass
class Account:
    token: str = field(repr=False)
    extra: dict = field(default_factory=dict)  # Tests point Claude Code at a scripted model here.


def check_settings(model):
    if not isinstance(model, dict) or set(model) != SETTINGS:
        raise PlanError("Model settings must be: " + ", ".join(sorted(SETTINGS)))
    if not isinstance(model["id"], str) or not re.fullmatch(r"claude-[a-z0-9-]+", model["id"]):
        raise PlanError("Name the model by its full ID")
    if model["effort"] not in EFFORTS:
        raise PlanError("Unknown effort")
    if not all(type(model[k]) is int and model[k] > 0 for k in ("max_turns", "command_seconds")):
        raise PlanError("Model limits must be positive integers")
    if not isinstance(model["claude_code"], str):
        raise PlanError("Pin the Claude Code version")


def check_prompt(prompt):
    """Refuse a prompt that Claude Code would expand on the host instead of passing it on."""
    if not isinstance(prompt, str) or not prompt.strip() or "@" in prompt or prompt.lstrip()[0] in "/!#":
        raise PlanError("A prompt needs text without @, and may not start with /, ! or #")


def check_program(model):
    """Refuse another version of Claude Code, because its tools could differ, and settings we can't turn off."""
    found = [path for path in MANAGED if os.path.exists(path)]
    if found:
        raise PlanError(f"This computer has managed Claude Code settings: {found[0]}")
    try:
        done = subprocess.run([PROGRAM, "--version"], capture_output=True, text=True, timeout=60,
                              env=dict(PATH=os.environ["PATH"], HOME="/nonexistent"))
    except (OSError, subprocess.TimeoutExpired) as error:
        raise PlanError("Claude Code is missing. Run make claude first.") from error
    if done.stdout.split(" ")[0] != model["claude_code"]:
        raise PlanError(f"The plan needs Claude Code {model['claude_code']}, found {done.stdout.strip()!r}")


def take_account():
    """Take the token out of the environment, so that no other child process can inherit it."""
    token = os.environ.pop(SOURCE, "").strip()
    return Account(token) if token else None


class Conversation:
    """One trial's exchange with the model and its log."""

    def __init__(self, account, model, prompt, seconds, log):
        self.account, self.model, self.prompt, self.seconds, self.log = account, model, prompt, seconds, log
        self.lock, self.calling = threading.Lock(), threading.Lock()
        self.started, self.size = time.monotonic(), 0
        self.asked, self.ran, self.refused = 0, 0, []
        self.command_seconds, self.gone, self.fault, self.over = 0.0, None, None, False
        self.checked, self.final = threading.Event(), None
        self.waiting = None  # When the model was last asked, until it starts to answer.
        self.retried, self.stop, self.open = False, None, set()  # Calls that still have no result.

    def note(self, kind, **details):
        line = json.dumps(dict(at=round(time.monotonic() - self.started, 3), kind=kind, **details)).encode() + b"\n"
        with self.lock:
            self.size += len(line)
            if self.size > MAX_LOG:
                raise RunnerFault("The log of this trial is too large")
            self.log.write(line)
            self.log.flush()

    def usage(self):
        final = self.final or {}
        return dict(model=self.model["id"], turns=final.get("num_turns"), commands=self.ran, refused_calls=self.refused,
                    tokens=final.get("modelUsage"), command_seconds=round(self.command_seconds, 3))

    # Commands from the model

    def act(self, shell, given):
        """Run one command in the container and return the text for the model."""
        if not isinstance(given, dict) or set(given) != {"command"} or not isinstance(given["command"], str):
            return "Call this tool with one text field named command.", True
        if not self.checked.wait(10):
            return "The trial has not started.", True
        seconds = min(self.model["command_seconds"], self.started + self.seconds - time.monotonic())
        if self.over or seconds <= 0:
            return "The trial has ended.", True
        self.ran += 1
        self.note("command", command=given["command"])
        begun = time.monotonic()
        try:
            result = shell.run(given["command"], seconds)
        except ShellGone as error:
            self.gone = str(error)
            self.note("shell_gone", reason=self.gone)
            return "The container is gone.", True
        finally:
            self.command_seconds += time.monotonic() - begun
        self.note("result", **result)
        ending = f"stopped after {seconds:.0f} seconds" if result["timed_out"] else f"exit code {result['exit_code']}"
        cut = f"\n[{result['cut']} more bytes were cut]" if result["cut"] else ""
        return f"{ending}\n{result['output']}{cut}", result["timed_out"]

    def serve(self, listener, shell):
        """Answer the tool program, one command at a time."""
        def answer(line):
            with line:
                try:
                    line.settimeout(10)  # A silent caller must not hold up the end of the trial.
                    with line.makefile("rb") as source:
                        given = json.loads(source.readline())
                except (OSError, ValueError):
                    return
                try:
                    with self.calling:
                        text = self.act(shell, given)
                    line.sendall(json.dumps(text).encode() + b"\n")
                except OSError:
                    pass  # Claude Code went away. Its own ending is reported.
                except Exception as error:
                    self.fault = f"A command could not be passed on: {error!r}"
        while True:
            try:
                line, _ = listener.accept()
            except OSError:
                return
            threading.Thread(target=answer, args=(line,), daemon=True).start()

    # Events from Claude Code

    def check_start(self, event):
        """Compare what Claude Code offers the model with the one tool that it may offer."""
        found = dict(tools=event.get("tools"), servers=[(s.get("name"), s.get("status")) for s in event.get("mcp_servers") or []], skills=event.get("skills"),
                     commands=event.get("slash_commands"), model=event.get("model"),
                     version=event.get("claude_code_version"), mode=event.get("permissionMode"))
        wanted = dict(tools=[TOOL], servers=[(SERVER, "connected")], skills=[], commands=[],
                      model=self.model["id"], version=self.model["claude_code"], mode="dontAsk")
        wrong = {k: found[k] for k in wanted if found[k] != wanted[k]}
        if wrong:
            raise RunnerFault(f"Claude Code did not start with exactly one tool: {json.dumps(wrong)[:500]}")
        self.checked.set()

    def read(self, event):
        """Check one event. Return the trial's status when the model has finished."""
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            self.check_start(event)
            self.waiting = time.monotonic()
        elif kind == "system" and event.get("subtype") == "api_retry":
            self.waiting, self.retried = self.waiting or time.monotonic(), True
        elif kind == "stream_event":
            if event["event"]["type"] == "message_start":  # Closing events can arrive after a command's result.
                self.waiting, self.retried, self.stop = None, False, None
            self.stop = (event["event"].get("delta") or {}).get("stop_reason") or self.stop
        elif kind == "user":
            content = event["message"]["content"]
            self.open -= {b.get("tool_use_id") for b in content if isinstance(b, dict)}
            if not self.open:  # Otherwise a command is still running and nobody waits for the model.
                self.waiting = time.monotonic()
        elif kind == "assistant":
            message = event["message"]
            if not self.checked.is_set() or event.get("parent_tool_use_id"):
                raise RunnerFault("A model answered outside the checked conversation")
            if event.get("error") or message["model"] == "<synthetic>":
                return None  # Claude Code reports its own failure. The final event has the details.
            if message["model"] != self.model["id"]:
                raise RunnerFault(f"Another model answered: {message['model']}")
            calls = {block["id"] for block in message["content"] if block["type"] == "tool_use"}
            if calls:  # The first command of a message can end before the model has written the second.
                self.open, self.waiting = self.open | calls, None
            for block in message["content"]:
                if block["type"] == "tool_use" and block["name"] == TOOL:
                    self.asked += 1
                elif "tool" in block["type"]:
                    self.refused.append(block.get("name", block["type"]))
        elif kind == "result":
            self.final = event
            if any((event.get("usage") or {}).get("server_tool_use", {}).values()):
                raise RunnerFault("A tool ran on Anthropic's servers")
            if set(event.get("modelUsage") or {}) - {self.model["id"]}:
                raise RunnerFault(f"Another model was used: {sorted(event['modelUsage'])}")
            if event["subtype"] == "error_max_turns":
                return "turn_limit"
            if event.get("stop_reason") == "refusal":
                return "refused"
            if self.stop in ("max_tokens", "model_context_window_exceeded") \
                    and not self.retried and not event.get("api_error_status"):
                return "answer_limit"  # Claude Code reports this as an API error, but without a status.
            if event["subtype"] != "success" or event["is_error"]:
                raise RunnerFault(f"Claude Code failed: {str(event.get('result') or event['subtype'])[:300]}")
            if not event.get("modelUsage"):
                raise RunnerFault("Claude Code finished without asking the model")
            return "completed"
        return None

    def command(self, address):
        server = dict(command=sys.executable, args=["-I", "-B", str(HERE / "tool.py"), str(address)])
        return [PROGRAM, "--print", "--model", self.model["id"], "--effort", self.model["effort"],
                "--tools", "", "--strict-mcp-config", "--mcp-config", json.dumps(dict(mcpServers={SERVER: server})),
                "--allowedTools", TOOL, "--permission-mode", "dontAsk", "--setting-sources", "",
                "--disable-slash-commands", "--no-chrome", "--no-session-persistence",
                "--system-prompt", SYSTEM, "--max-turns", str(self.model["max_turns"]),
                "--output-format", "stream-json", "--verbose", "--include-partial-messages"]

    def environment(self, home):
        """Pass nothing from the caller but the search path and proxy settings."""
        kept = {name: os.environ[name] for name in ("PATH", *PROXY) if name in os.environ}
        return {**kept, "HOME": str(home), "CLAUDE_CONFIG_DIR": str(home), "TMPDIR": str(home), TOKEN_NAME: self.account.token,
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1",
                "ENABLE_TOOL_SEARCH": "false", **self.account.extra}

    def __call__(self, shell):
        """Talk until the model stops or a limit is reached. Return the trial's status."""
        self.started = time.monotonic()
        self.note("start", system=SYSTEM, prompt=self.prompt, settings=self.model)
        with tempfile.TemporaryDirectory(prefix="trial-", ignore_cleanup_errors=True) as folder, \
                socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            # The model can see the name of the empty folder. The runner's files stay elsewhere.
            home, empty, address = Path(folder) / "home", Path(folder) / "empty", Path(folder) / "socket"
            home.mkdir()
            empty.mkdir()
            listener.bind(str(address))
            listener.listen()
            threading.Thread(target=self.serve, args=(listener, shell), daemon=True).start()
            process = subprocess.Popen(self.command(address), cwd=empty, env=self.environment(home),
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                       start_new_session=True)
            lines = queue.Queue()

            def pump():
                for line in process.stdout:
                    lines.put(line)
                lines.put(None)

            threading.Thread(target=pump, daemon=True).start()
            try:
                process.stdin.write(self.prompt.encode())
                process.stdin.close()
                return self.follow(lines)
            except BrokenPipeError as error:
                raise RunnerFault("Claude Code did not start") from error
            finally:
                self.over = True
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                listener.close()
                with self.calling:  # A command may still be running. Its container ends next.
                    pass

    def follow(self, lines):
        while True:
            if self.fault:
                raise RunnerFault(self.fault)
            if self.gone:
                return "shell_gone"
            if time.monotonic() - self.started > self.seconds:
                if self.waiting and (self.retried or time.monotonic() - self.waiting > PATIENCE):
                    raise RunnerFault("The model was not answering when the time ran out")
                return "timeout"
            try:
                line = lines.get(timeout=0.1)
            except queue.Empty:
                continue
            if line is None:
                raise RunnerFault("Claude Code ended without a result")
            try:
                event = json.loads(line)
            except ValueError as error:
                raise RunnerFault("Claude Code wrote something unreadable") from error
            if event.get("type") != "stream_event":  # Fragments repeat what the whole message says.
                self.note("event", event=event)
            status = self.read(event)
            if status:
                if not self.checked.is_set():
                    raise RunnerFault("Claude Code never reported its tools")
                if self.ran > self.asked:
                    raise RunnerFault("More commands ran than the model asked for")
                return "shell_gone" if self.gone else status
