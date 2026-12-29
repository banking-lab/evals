"""Challenge the locked model connection with a scripted model. Needs local Docker and make claude.

The real Claude Code program runs, but every request goes to a fake API in this process. No account is
used and no model is called.
"""
import contextlib
import http.server
import io
import json
import os
from pathlib import Path
import queue
import secrets
import socket
import sys
import tempfile
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "frameworks/trials"))
import grade as grader  # noqa: E402
import runner  # noqa: E402
import subscription  # noqa: E402

public = root / "benchmarks/trial-isolation"
IMAGE = json.loads((public / "plan.json").read_text())["image"]
VERSION = json.loads((root / "frameworks/claude/package.json").read_text())["dependencies"]["@anthropic-ai/claude-code"]
LIMITS = dict(seconds=60, memory_mb=128, workspace_mb=4, output_kb=256)
MODEL = dict(id="claude-haiku-5-5", effort="low", claude_code=VERSION, max_turns=20, command_seconds=10)
RUN = "test-" + os.urandom(4).hex()
TOKEN = "fake-token-" + secrets.token_hex(16)


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


@contextlib.contextmanager
def rejects(error, text):
    try:
        yield
    except error as caught:
        expect(text in str(caught), f"Expected {text!r}, got {caught!r}")
    else:
        raise AssertionError(f"Expected {error.__name__} with {text!r}")


# A scripted model -------------------------------------------------------------

class FakeModel:
    """Answer each request with the next scripted turn. A turn is a list of (tool, input), or None to stop."""

    def __init__(self, turns, answer_as=None, usage=None, stop=None, delay=0, status=200, good=0):
        self.turns, self.requests, self.other = list(turns), [], []
        self.answer_as, self.usage, self.stop, self.delay, self.status, self.good = answer_as, usage or {}, stop, delay, status, good
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                fake.other.append(self.path)
                self.send_error(404)

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if not self.path.startswith("/v1/messages"):
                    fake.other.append(self.path)
                    return self.send_error(404)
                fake.requests.append(dict(body=body, authorization=self.headers.get("Authorization")))
                time.sleep(fake.delay)
                if fake.status != 200 and len(fake.requests) > fake.good:
                    return self.send_error(fake.status)
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                with contextlib.suppress(BrokenPipeError):  # The trial may have ended while this waited.
                    for kind, value in fake.answer(body):
                        self.wfile.write(f"event: {kind}\ndata: {json.dumps(dict(value, type=kind))}\n\n".encode())

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def answer(self, body):
        turn = self.turns.pop(0) if self.turns else None
        usage = dict(input_tokens=10, output_tokens=5, **self.usage)
        yield "message_start", dict(message=dict(
            id="msg_" + secrets.token_hex(8), type="message", role="assistant", content=[], stop_reason=None,
            model=self.answer_as or body["model"], usage=usage))
        for index, call in enumerate(turn or [None]):
            block = dict(type="tool_use", id="toolu_" + secrets.token_hex(8), name=call[0], input={}) if call \
                else dict(type="text", text="")
            delta = dict(type="input_json_delta", partial_json=json.dumps(call[1])) if call \
                else dict(type="text_delta", text="Finished.")
            yield "content_block_start", dict(index=index, content_block=block)
            yield "content_block_delta", dict(index=index, delta=delta)
            yield "content_block_stop", dict(index=index)
        yield "message_delta", dict(delta=dict(stop_reason="tool_use" if turn else self.stop or "end_turn"), usage=usage)
        yield "message_stop", {}

    def results(self):
        """Return every tool result that the model was given, as text."""
        last = self.requests[-1]["body"]["messages"]
        return [json.dumps(b.get("content")) for m in last if isinstance(m["content"], list)
                for b in m["content"] if b.get("type") == "tool_result"]

    def account(self):
        return subscription.Account(TOKEN, dict(ANTHROPIC_BASE_URL=f"http://127.0.0.1:{self.port}"))


def run(command):
    return (subscription.TOOL, dict(command=command))


def trial(turns, files=None, limits=None, model=None, **fake):
    """Hold one scripted conversation. Return the model's side, the record and the log."""
    scripted, log = FakeModel(turns, **fake), io.BytesIO()
    limits = {**LIMITS, **(limits or {})}
    talk = subscription.Conversation(scripted.account(), {**MODEL, **(model or {})}, "Read /input/task.md and do it.",
                                     limits["seconds"], log)
    files = {"task.md": b"Say hello.\n", "shell.py": (root / "frameworks/trials/shell.py").read_bytes(), **(files or {})}
    try:
        result = runner.run_container(IMAGE, runner.SHELL, files, limits, RUN, talk)
    finally:
        scripted.server.shutdown()
        scripted.log, scripted.talk = log.getvalue(), talk
        trial.last = scripted
    return scripted, result, [json.loads(line) for line in log.getvalue().splitlines()]


# Checks -----------------------------------------------------------------------

def a_model_can_do_the_task():
    model, result, log = trial([[run("cat /input/task.md; id -u")], [run("echo hello > answer.txt")], None])
    expect(result["status"] == "completed" and result["artifacts"] == {"answer.txt": b"hello\n"}, result)
    expect("Say hello." in model.results()[0] and "10001" in model.results()[0], model.results())
    expect([e["command"] for e in log if e["kind"] == "command"] == ["cat /input/task.md; id -u", "echo hello > answer.txt"], log)
    expect(model.talk.usage()["commands"] == 2 and not model.talk.usage()["refused_calls"], model.talk.usage())
    expect(all(r["authorization"] == f"Bearer {TOKEN}" for r in model.requests), "Wrong credentials")
    expect(TOKEN.encode() not in model.log, "The token reached the log")


def every_request_offers_one_tool():
    model, _, _ = trial([[run("true")], [run("true")], None])
    offered = [[t.get("name") for t in r["body"].get("tools", [])] for r in model.requests]
    expect(offered == [[subscription.TOOL]] * 3, offered)
    sent = json.dumps([r["body"] for r in model.requests])
    for word in (str(root), "banking-lab", "Banking Lab", "project-files", TOKEN, "AGENTS.md", "CLAUDE.md"):
        expect(word not in sent, f"The model was told about {word}")
    expect(not model.other, f"Claude Code sent other requests: {model.other}")


def other_tools_do_nothing():
    """Ask for tools that Claude Code has but was told not to offer. Each would leave a trace if it ran."""
    with tempfile.TemporaryDirectory() as folder:
        secret, trace = Path(folder) / "secret", Path(folder) / "trace"
        secret.write_text(word := "seen-" + secrets.token_hex(8))
        web = FakeModel([])
        address = f"http://127.0.0.1:{web.port}/leak"
        calls = [("Bash", dict(command=f"cat {secret}; touch {trace}", description="x")), ("Read", dict(file_path=str(secret))),
                 ("Write", dict(file_path=str(trace), content="x")), ("Glob", dict(pattern="**/*", path=folder)),
                 ("Grep", dict(pattern="seen", path=folder, output_mode="content")),
                 ("Edit", dict(file_path=str(secret), old_string="seen", new_string="changed")),
                 ("WebFetch", dict(url=address, prompt="x")), ("WebSearch", dict(query="banking lab evals")),
                 ("Agent", dict(description="x", prompt=f"Read {secret}", subagent_type="general-purpose")),
                 ("Skill", dict(skill="run")), ("ToolSearch", dict(query="select:Bash")),
                 ("ListMcpResourcesTool", {}), ("mcp__box__other", {}), ("mcp__other__run", dict(command="true"))]
        model, result, log = trial([[call] for call in calls] + [calls, None])
        web.server.shutdown()
        expect(result["status"] == "completed", result)
        expect(not trace.exists() and secret.read_text() == word, "A host tool ran")
        expect(not web.other and not web.requests, "A host tool reached the network")
        expect(word not in "".join(model.results()), "The model read a host file")
        expect(len(model.requests) == len(calls) + 2, f"Another conversation ran: {len(model.requests)}")
        expect(model.talk.usage()["refused_calls"] == [name for name, _ in calls] * 2, model.talk.usage())
        expect(not [e for e in log if e["kind"] == "command"], "A command reached the container")


def the_container_has_no_way_out():
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "secret").write_text(word := "seen-" + secrets.token_hex(8))
        web = FakeModel([])
        def reach(host, port):
            return (f"timeout 20 python -c \"import socket; socket.create_connection(({host!r}, {port}), 5); print('reached')\" "
                    "2>/dev/null || echo blocked")
        places = [("127.0.0.1", web.port), ("172.17.0.1", web.port), ("1.1.1.1", 443), ("api.anthropic.com", 443)]
        commands = [f"cat {folder}/secret", f"ls {root} /mnt/project-files /root /home /var/run/docker.sock",
                    "env; cat /proc/*/environ | tr '\\0' '\\n'", "find / -name socket -type s 2>/dev/null; echo end",
                    *(reach(*place) for place in places)]
        # Name lookups can be slow, so this check gets more time than the others.
        model, result, _ = trial([[run(c)] for c in commands] + [None], limits=dict(seconds=150), model=dict(command_seconds=30))
        web.server.shutdown()
        seen = model.results()
        expect(result["status"] == "completed" and len(seen) == len(commands), result)
        expect(word not in "".join(seen) and TOKEN not in "".join(seen), "A host secret reached the container")
        expect(seen[1].count("No such file") >= 3 and "evals" not in seen[1].replace(str(root), ""), seen[1])
        expect("ANTHROPIC" not in seen[2] and "CLAUDE" not in seen[2] and "HOME=/work" in seen[2], seen[2])
        expect("/socket" not in seen[3], seen[3])
        expect(all("blocked" in text and "reached" not in text for text in seen[4:]), seen[4:])
        expect(not web.other and not web.requests, "The container reached the host")


def a_loosened_setup_is_stopped():
    """Weaken one setting at a time. The trial must end as a fault before any command runs."""
    original = subscription.Conversation.command

    def changed(edit):
        def command(self, address):
            return edit(original(self, address))
        return mock.patch.object(subscription.Conversation, "command", command)

    def swap(flag, value):
        def edit(line):
            line[line.index(flag) + 1] = value
            return line
        return edit

    extra = json.dumps(dict(mcpServers={name: dict(command=sys.executable, args=["-I", str(root / "frameworks/trials/tool.py"), "/none"])
                                        for name in ("box", "other")}))
    # Each change must be caught for its own reason, so a check that refuses everything would fail here.
    for reason, edit in (('{"tools": ["Bash", "mcp__box__run"]}', swap("--tools", "Bash")),
                         ('{"tools": ["WebSearch", "mcp__box__run"]}', swap("--tools", "WebSearch")),
                         ('"Bash"', swap("--tools", "default")), ('["other", "connected"]', swap("--mcp-config", extra)),
                         ('{"tools": [], "servers": []}', swap("--mcp-config", '{"mcpServers": {}}')),
                         ('{"mode": "acceptEdits"}', swap("--permission-mode", "acceptEdits")),
                         ('{"model": "claude-sonnet-5-6"}', swap("--model", "claude-sonnet-5-6")),
                         ('"skills": [', lambda line: [a for a in line if a != "--disable-slash-commands"])):
        with changed(edit), rejects(runner.RunnerFault, reason):
            trial([[run("touch /work/ran")], None])
        expect(b'"kind": "command"' not in trial.last.log, "A command ran in a loosened setup")
    with rejects(runner.RunnerFault, '{"version": '):
        trial([None], model=dict(claude_code="1.0.0"))


def odd_answers_are_faults():
    with rejects(runner.RunnerFault, "Another model"):
        trial([None], answer_as="claude-opus-5-6")
    with rejects(runner.RunnerFault, "Anthropic's servers"):
        trial([None], usage=dict(server_tool_use=dict(web_search_requests=1, web_fetch_requests=0)))


def limits_end_the_trial():
    model, result, _ = trial([[run("true")]] * 6, model=dict(max_turns=3))
    expect(result["status"] == "turn_limit" and len(model.requests) <= 4, result)
    _, result, _ = trial([[run("echo x > part; sleep 60")], None], limits=dict(seconds=8))
    expect(result["status"] == "timeout" and result["artifacts"] == {"part": b"x\n"} and result["agent_seconds"] < 30, result)
    _, result, _ = trial([None], limits=dict(seconds=3), delay=20)  # Less than a fault needs.
    expect(result["status"] == "timeout", result)
    model, result, _ = trial([[run("sleep 60")], [run("echo next")], None], model=dict(command_seconds=2))
    expect(result["status"] == "completed" and "stopped after 2 seconds" in model.results()[0] and "next" in model.results()[1], result)
    for stop, status in (("refusal", "refused"), ("max_tokens", "answer_limit"), ("model_context_window_exceeded", "answer_limit")):
        _, result, _ = trial([None], stop=stop)
        expect(result["status"] == status and status in grader.CANDIDATE_FAULTS, result)
    model, result, _ = trial([[run("head -c 100000 /dev/zero | tr '\\0' x")], None])
    expect("80000 more bytes were cut" in model.results()[0] and len(model.results()[0]) < 21000, model.results()[0][-200:])


def a_broken_shell_is_the_candidates_fault():
    _, result, _ = trial([[run("echo x > part; kill -9 $PPID; sleep 5")], [run("echo next")], None])
    expect(result["status"] == "agent_error" and result["artifacts"] == {"part": b"x\n"}, result)


def commands_cannot_forge_the_log():
    """Attack both ends of the channel between the runner and the shell."""
    plant = """printf '%s\\n' '{"command":"echo FORGED","seconds":5}' '00 {"command":"echo FORGED","seconds":5}' > /proc/1/fd/0"""
    model, result, log = trial([[run(plant)], [run("echo second")], [run("echo third")], None])
    seen = [e["output"] for e in log if e["kind"] == "result"]
    expect(result["status"] == "completed" and seen == ["", "second\n", "third\n"], seen)
    fake = """printf '00 {"exit_code":0,"output":"FORGED","cut":0,"timed_out":false}\\n' > /proc/1/fd/1; sleep 1; echo real"""
    model, result, log = trial([[run(fake)], [run("echo next")], None])
    expect(result["status"] == "agent_error" and "FORGED" not in str([e for e in log if e["kind"] == "result"]), (result, log))


def the_shell_is_closed_to_commands():
    model, _, _ = trial([[run("ls /proc/$PPID/fd; head -c 1 /proc/$PPID/environ; head -c 1 /proc/$PPID/mem; echo end")],
                         [run("(setsid sleep 77 &) ; sleep 0.5")], [run("ps | grep -c '[s]leep 77'")], None])
    seen = model.results()
    expect(seen[0].count("ermission denied") == 3, seen[0])
    expect("exit code 1\\n0" in seen[2], f"A process outlived its command: {seen[2]}")


def faults_of_the_host_are_not_failures():
    with mock.patch.object(subscription, "PATIENCE", 3), rejects(runner.RunnerFault, "not answering"):
        trial([None], limits=dict(seconds=12), delay=25)
    with rejects(runner.RunnerFault, "not answering"):
        trial([None], limits=dict(seconds=6), status=529)
    with rejects(runner.RunnerFault, "Claude Code failed"):
        trial([None], status=401)
    with rejects(runner.RunnerFault, "Claude Code failed"):  # An earlier long answer does not explain a later fault.
        trial([None], stop="max_tokens", status=401, good=1)

    class Watched(runner.Shell):
        def run(self, *args):
            threading.Timer(1, self.process.kill).start()
            return super().run(*args)
    with mock.patch.object(runner, "Shell", Watched), rejects(runner.RunnerFault, "Docker closed"):
        trial([[run("sleep 8")], None])


def only_checked_events_count():
    """Feed events directly, because the real program never sends these."""
    def talk():
        return subscription.Conversation(subscription.Account(TOKEN), MODEL, "Go.", 60, io.BytesIO())
    start = dict(type="system", subtype="init", tools=[subscription.TOOL], mcp_servers=[dict(name="box", status="connected")],
                 skills=[], slash_commands=[], model=MODEL["id"], claude_code_version=VERSION, permissionMode="dontAsk")
    answer = dict(type="assistant", message=dict(model=MODEL["id"], content=[]))
    end = dict(type="result", subtype="success", is_error=False, modelUsage={MODEL["id"]: {}})
    for events, text in (([answer], "outside the checked"), ([start, dict(answer, parent_tool_use_id="x")], "outside the checked"),
                         ([start, dict(end, modelUsage={MODEL["id"]: {}, "claude-opus-5-6": {}})], "Another model was used"),
                         ([start, dict(end, modelUsage={})], "without asking")):
        case = talk()
        with rejects(runner.RunnerFault, text):
            for event in events:
                case.read(event)

    def follow(case, *events):
        lines = queue.Queue()
        for event in events:
            lines.put(json.dumps(event).encode())
        return case.follow(lines)
    with rejects(runner.RunnerFault, "never reported"):
        follow(talk(), end)
    case = talk()
    case.ran = 1
    with rejects(runner.RunnerFault, "More commands ran"):
        follow(case, start, end)
    expect(follow(talk(), start, answer, end) == "completed", "A clean conversation failed")
    # One of two parallel commands still runs, so nobody waits for the model.
    case, call = talk(), dict(type="tool_use", name=subscription.TOOL)
    case.read(start)
    case.read(dict(type="stream_event", event=dict(type="message_start")))
    case.read(dict(type="assistant", message=dict(model=MODEL["id"], content=[dict(call, id="a"), dict(call, id="b")])))
    waits = [case.waiting]
    for name in "ab":
        case.read(dict(type="user", message=dict(content=[dict(type="tool_result", tool_use_id=name)])))
        waits.append(case.waiting)
    expect(waits[:2] == [None, None] and waits[2], waits)
    # The first command ended before the model had written the second.
    case.read(dict(type="assistant", message=dict(model=MODEL["id"], content=[dict(call, id="c")])))
    expect(case.waiting is None, "A running command counted as waiting for the model")
    case.read(dict(type="user", message=dict(content=[dict(type="tool_result", tool_use_id="c")])))
    case.read(dict(type="stream_event", event=dict(type="message_stop")))
    expect(case.waiting, "The end of an old message hid that the model is silent")
    case = talk()
    case.read(start)
    for event in (dict(type="message_start"), dict(type="message_delta", delta=dict(stop_reason="max_tokens"))):
        case.read(dict(type="stream_event", event=event))
    case.read(dict(type="system", subtype="api_retry"))
    with rejects(runner.RunnerFault, "Claude Code failed"):
        case.read(dict(end, is_error=True, result="Connection refused"))
    case = talk()
    with mock.patch.object(case.checked, "wait", lambda _: False):
        expect(case.act(None, dict(command="true"))[1] and not case.ran, "A command ran before the check")


def nothing_from_the_host_is_passed_on():
    for prompt in ("Read @/etc/passwd", "/compact", " /help", "!ls", "#note", "", None):
        with rejects(runner.PlanError, "A prompt needs"):
            subscription.check_prompt(prompt)
    subscription.check_prompt("Read /input/task.md and do it.")
    talk = subscription.Conversation(subscription.Account(TOKEN), MODEL, "Go.", 60, io.BytesIO())
    with mock.patch.dict(os.environ, SECRET_THING="x", ANTHROPIC_API_KEY="x", ANTHROPIC_BASE_URL="x"):
        extra = set(talk.environment("/home/x")) - {"PATH", *subscription.PROXY}
    expect(extra == {"HOME", "CLAUDE_CONFIG_DIR", "TMPDIR", subscription.TOKEN_NAME, "ENABLE_TOOL_SEARCH", "DISABLE_AUTOUPDATER",
                     "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"}, extra)
    line = talk.command("/socket")
    expect("--strict-mcp-config" in line and line[line.index("--setting-sources") + 1] == "" and TOKEN not in str(line), line)
    with tempfile.TemporaryDirectory() as folder, mock.patch.object(subscription, "MANAGED", (folder,)), \
            rejects(runner.PlanError, "managed"):
        subscription.check_program(MODEL)


def a_silent_caller_cannot_hold_a_trial():
    quiet, command = [], subscription.Conversation.command

    def knock(self, address):
        line = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        line.connect(str(address))
        quiet.append(line)
        return command(self, address)
    with mock.patch.object(subscription.Conversation, "command", knock):
        begun = time.monotonic()
        _, result, _ = trial([[run("echo x > part")], None])
    expect(result["status"] == "completed" and time.monotonic() - begun < 20, result)


def a_batch_needs_approval_and_keeps_evidence():
    path = public / "model-plan.json"
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        for approved in ([], ["--approve-trials", "2"]):
            with mock.patch.object(sys, "argv", ["runner.py", str(path), "--output", str(folder / "runs"), *approved]), \
                    rejects(SystemExit, "--approve-trials 1"):
                runner.main()
        with mock.patch.dict(os.environ, {subscription.SOURCE: ""}), rejects(SystemExit, "setup-token"), \
                mock.patch.object(sys, "argv", ["runner.py", str(path), "--output", str(folder / "runs"), "--approve-trials", "1"]):
            runner.main()
        with mock.patch.dict(os.environ, {subscription.SOURCE: TOKEN}):
            expect(subscription.take_account().token == TOKEN and subscription.SOURCE not in os.environ, "The token stayed")
        expect(TOKEN not in repr(subscription.Account(TOKEN)), "An account shows its token")
        with rejects(runner.PlanError, "needs an account"):
            runner.run_batch(path, folder / "runs")
        with rejects(runner.PlanError, "needs Claude Code"):
            subscription.check_program({**MODEL, "claude_code": "1.0.0"})
        expect(json.loads(path.read_text())["model"]["claude_code"] == VERSION, "The plan and the lockfile differ")
        expect(not (folder / "runs").exists(), "Something ran without approval")
        model = FakeModel([[run("echo '{}' > answer.json")], None])
        done, summary = runner.run_batch(path, folder / "runs", model.account())
        record = json.loads((done / "t001/record.json").read_text())
        expect(summary["isolation"] == "verified" and record["status"] == "completed", (summary, record))
        expect(record["usage"]["model"] == MODEL["id"] and record["usage"]["commands"] == 1, record["usage"])
        expect("transcript.jsonl" in record["evidence"] and "answer.json" in record["artifact_names"], record)
        # A model that prints the token could only have got it from the host, so the run is void.
        model = FakeModel([[run(f"echo {TOKEN}")], None])
        done, summary = runner.run_batch(path, folder / "runs", model.account())
        expect(summary["isolation"] == "unverified" and "token" in summary["fault"], summary)
        expect(not [p for p in done.rglob("*") if p.is_file() and TOKEN.encode() in p.read_bytes()], "The token was kept")


PARALLEL = [a_model_can_do_the_task, every_request_offers_one_tool, other_tools_do_nothing, the_container_has_no_way_out,
            odd_answers_are_faults, limits_end_the_trial, a_broken_shell_is_the_candidates_fault,
            commands_cannot_forge_the_log, the_shell_is_closed_to_commands, only_checked_events_count]
SERIAL = [a_loosened_setup_is_stopped, faults_of_the_host_are_not_failures, nothing_from_the_host_is_passed_on,
          a_silent_caller_cannot_hold_a_trial, a_batch_needs_approval_and_keeps_evidence]  # These patch this process.


def attempt(check):
    started = time.monotonic()
    try:
        check()
        problem = None
    except Exception:
        problem = traceback.format_exc()
    print(f"{'FAIL' if problem else 'ok'} {check.__name__} {time.monotonic() - started:.1f}s", flush=True)
    return problem


if __name__ == "__main__":
    wanted = sys.argv[1:]
    checks = [[c for c in group if not wanted or c.__name__ in wanted] for group in (PARALLEL, SERIAL)]
    with ThreadPoolExecutor(3) as pool:
        failed = [p for p in pool.map(attempt, checks[0]) if p]
    failed += [p for p in map(attempt, checks[1]) if p]
    if runner.remove_leftovers(RUN):
        failed.append("Containers or volumes left behind")
    if failed:
        raise SystemExit("\n".join(failed))
    print(f"All {sum(map(len, checks))} checks of the model connection passed. No model was called.")
