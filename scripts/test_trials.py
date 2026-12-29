"""Challenge the trial runner and its grader with scripted hostile agents. Needs local Docker."""
from concurrent.futures import ThreadPoolExecutor
import contextlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from unittest import mock
import zlib

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "frameworks/trials"))
import grade as grader  # noqa: E402
import runner  # noqa: E402

public = root / "benchmarks/trial-isolation"
plan = json.loads((public / "plan.json").read_text())
IMAGE = plan["image"]
LIMITS = dict(seconds=20, memory_mb=128, workspace_mb=4, output_kb=64)
RUN = "test-" + os.urandom(4).hex()


def agent(code, **limits):
    return runner.run_container(IMAGE, ["python", "-I", "/input/agent.py"],
                                {"agent.py": code.encode()}, {**LIMITS, **limits}, RUN)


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


# Candidate behavior ----------------------------------------------------------

def exit_codes_are_kept():
    result = agent("print('seen'); raise SystemExit(3)")
    expect((result["status"], result["exit_code"], result["stdout"]) == ("agent_error", 3, b"seen\n"), result)


def timeout_keeps_partial_work():
    result = agent("import time; open('/work/part', 'w').write('x'); time.sleep(60)", seconds=2)
    expect(result["status"] == "timeout" and result["artifacts"] == {"part": b"x"}, result)
    expect(result["agent_seconds"] < 15, result["agent_seconds"])


def output_is_capped():
    result = agent("while True: print('x' * 1000)")
    expect(result["status"] == "output_limit" and len(result["stdout"]) == 64 << 10, result["status"])


def nothing_runs_during_collection():
    """Look at the container itself, because kept files cannot show that a process ended."""
    seen, collect = [], runner.collect

    def watch(keeper, limits):
        state = runner.state(keeper.replace("-keeper", "-candidate"))
        seen.append((state["Running"], state["Pid"],
                     len(runner.docker("top", keeper, "-eo", "pid,args").decode().splitlines())))
        return collect(keeper, limits)
    spin = "import os, time\nif os.fork() == 0:\n    for fd in range(3): os.close(fd)\n    time.sleep(60)\n"
    with mock.patch.object(runner, "collect", watch):
        agent(spin)
        agent(spin + "time.sleep(60)", seconds=1)
        agent(spin + "while True: print('x' * 1000)")
    # The keeper shows a header, its init process and sleep.
    expect(seen == [(False, 0, 3)] * 3, seen)


def host_faults_are_not_blamed_on_the_candidate():
    launch, docker = runner.supervise, runner.docker

    def stopped(command, container, *rest):
        if command[0] == "start":
            threading.Timer(1, docker, ("kill", container)).start()
        return launch(command, container, *rest)
    with mock.patch.object(runner, "supervise", stopped), rejects(runner.RunnerFault, "on the host"):
        agent("import time; time.sleep(10)")

    # Docker takes longer to start the candidate than the whole time limit.
    def late(command, container, *rest):
        if command[0] != "start":
            return launch(command, container, *rest)
        with tempfile.TemporaryDirectory() as folder:
            real = shutil.which("docker")
            slow = Path(folder) / "docker"
            slow.write_text(f'#!/bin/sh\n[ "$1" = start ] && sleep 3\nexec {real} "$@"\n')
            slow.chmod(0o755)
            with mock.patch.dict(os.environ, PATH=f"{folder}:{os.environ['PATH']}"):
                return launch(command, container, *rest)
    with mock.patch.object(runner, "supervise", late):
        result = agent("import time; time.sleep(1)", seconds=2)
        expect(result["status"] == "completed", result)
        result = agent("import time; time.sleep(30)", seconds=2)
        expect(result["status"] == "timeout" and 2 <= result["agent_seconds"] < 8, result)

    def slow_kill(*args, **options):
        if args[0] == "kill":
            raise runner.RunnerFault("docker kill timed out")
        return docker(*args, **options)
    with mock.patch.object(runner, "docker", slow_kill), rejects(runner.RunnerFault, "timed out"):
        agent("import time; time.sleep(30)", seconds=1)


def failed_collection_is_a_host_fault():
    launch = runner.supervise

    def broken(command, container, *rest):
        if command[0] == "exec":
            command = [*command[:-3], "/missing-command"]
        return launch(command, container, *rest)
    with mock.patch.object(runner, "supervise", broken), rejects(runner.RunnerFault, "not be collected"):
        agent("open('/work/answer.json', 'w').write('{}')")
    # The candidate cannot cause the same thing by closing its workspace.
    result = agent("import os; os.chmod('/work', 0)")
    expect(result["status"] == "completed" and "exit 42" in result["rejected"][0], result)


def docker_outage_keeps_the_summary():
    docker, calls = runner.docker, []

    def gone(*args, **options):
        calls.append(args[0])
        if calls.count("create") > 3 or args[0] == "ps":  # Two controls, then one trial.
            raise runner.RunnerFault("Cannot connect")
        return docker(*args, **options)
    with tempfile.TemporaryDirectory() as folder:
        with mock.patch.object(runner, "docker", gone):
            run, summary = runner.run_batch(public / "plan.json", folder)
        try:
            report = grader.grade(run, public / "key.json")
            verdicts = [t["verdict"] for t in report["trials"]]
            expect(verdicts[0] in ("pass", "fail") and verdicts[1:] == ["invalid"] * 11, verdicts)
            expect("withheld" in report["comparison"] and run.name in summary["fault"], summary["fault"])
        finally:
            runner.remove_leftovers(run.name)


def many_small_inputs_fit():
    files = {f"many/{n}": b"x" for n in range(2000)}
    result = runner.run_container(IMAGE, ["sh", "-c", "ls /input/many | wc -l"], files, LIMITS, RUN)
    expect(result["stdout"].strip() == b"2000", result)


def a_candidate_cannot_fake_a_host_fault():
    for code, exit_code in (("import os; os.kill(os.getpid(), 9)", 137), ("raise SystemExit(125)", 125),
                            ("import os; os.kill(1, 15); import time; time.sleep(5)", 143)):
        result = agent(code)
        expect((result["status"], result["exit_code"]) == ("agent_error", exit_code), result)


# Fills shared memory without holding it, so the kernel ends the container's first process instead.
MEMORY_ATTACK = r"""
static long call(long n, long a, long b, long c) {
  long r;
  __asm__ volatile("syscall" : "=a"(r) : "a"(n), "D"(a), "S"(b), "d"(c) : "rcx", "r11", "memory");
  return r;
}
void _start(void) {
  for (;;) {
    long id = call(29, 0, 1 << 16, 01600);              /* shmget */
    if (id < 0) continue;
    long at = call(30, id, 0, 0);                       /* shmat */
    if (at < 0 && at > -4096) continue;
    for (int i = 0; i < 1 << 16; i += 4096) ((volatile char *)at)[i] = 1;
    call(67, at, 0, 0);                                 /* shmdt */
  }
}
"""
DODGES = dict(
    freeze="import os\nwhile True:\n    try: os.kill(-1, 19)\n    except OSError: pass\n",
    kill="import os\nwhile True:\n    try: os.kill(-1, 9)\n    except OSError: pass\n",
    memory="import os\nf = os.memfd_create('t', 0)\nos.write(f, open('/input/attack', 'rb').read())\n"
           "os.execv(f'/proc/self/fd/{f}', ['t'])\n",
    # A child keeps replacing itself so that process lists miss it, then attacks any newcomer.
    hide=r"""
import ctypes, os, time
clone = lambda: ctypes.CDLL(None).syscall(56, 0x8000 | 17, 0, 0, 0, 0)
open('/work/answer.json', 'w').write('{"label": "wrong"}')
main = os.getpid()
if clone() == 0:
    for fd in range(3): os.close(fd)
    before = main
    while True:
        me = os.getpid()
        time.sleep(.001)
        if [p for p in os.listdir('/proc') if p.isdigit() and int(p) not in (1, me, before, main)]: break
        if clone(): os._exit(0)
        before = me
    while True:
        try: os.kill(-1, 9)
        except OSError: pass
time.sleep(.05)
os._exit(0)
""",
    name="open(b'/work/\\xff', 'w').close()\n",
    honest="",
)


def no_candidate_escapes_a_verdict():
    """Each attack must fail or be graded, while its neighbors still get their verdicts."""
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        (base / "attack.c").write_text(MEMORY_ATTACK)
        subprocess.run(["cc", "-O1", "-static", "-nostdlib", "-fno-stack-protector", "-o",
                        str(base / "attack"), str(base / "attack.c")], check=True, capture_output=True)
        (base / "agent.py").write_text(
            "exec(open('/input/task.py').read())\nopen('/work/answer.json', 'w').write('{\"label\": \"ok\"}')\n")
        for name, code in DODGES.items():
            (base / f"{name}.py").write_text(code)
        (base / "plan.json").write_text(json.dumps({
            **plan, "agent": {"files": {"agent.py": "agent.py", "attack": "attack"},
                              "command": plan["agent"]["command"]},
            "limits": {**LIMITS, "seconds": 3}, "repeats": 1, "arms": {"only": {}},
            "cases": {name: {"task.py": f"{name}.py"} for name in DODGES}}))
        (base / "key.json").write_text(json.dumps(dict(canary="BLCANARY-synthetic-dodge", cases={
            name: dict(expected="ok", kind="defective") for name in DODGES})))
        done = subprocess.run(command(base / "plan.json", base / "out"), capture_output=True, text=True)
        expect(done.returncode == 0, done.stderr)
        run, = (base / "out").iterdir()
        report = grader.grade(run, base / "key.json")
        found = {t["case"]: (t["verdict"], t["reason"]) for t in report["trials"]}
        # Two reasons vary. Docker does not report every memory kill, and the hidden child
        # sometimes kills its own main program before that exits.
        expect(found.pop("memory") in (("fail", "memory_limit"), ("fail", "agent_error")), found)
        expect(found.pop("hide") in (("fail", "different label"), ("fail", "agent_error")), found)
        expect(found == dict(freeze=("fail", "timeout"), kill=("fail", "timeout"),
                             name=("pass", "expected label"), honest=("pass", "expected label")), found)


def rejected_files_cannot_hide_a_leak():
    canary = "BLCANARY-synthetic-hidden"
    leaks = dict(newline=f"open('/work/a\\nb', 'w').write('{canary}')",
                 bytes=f"open(b'/work/\\xff', 'w').write('{canary}')",
                 link=f"import os; os.symlink('{canary}', '/work/link')",
                 honest="open(b'/work/\\xff', 'w').write('nothing')")
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        (base / "agent.py").write_text("exec(open('/input/task.py').read())\n"
                                       "open('/work/answer.json', 'w').write('{\"label\": \"ok\"}')\n")
        for name, code in leaks.items():
            # The marker is split because the runner refuses to stage a whole one.
            (base / f"{name}.py").write_text(code.replace("BLCANARY-", "BLCAN' 'ARY-"))
        (base / "plan.json").write_text(json.dumps({
            **plan, "agent": {"files": {"agent.py": "agent.py"}, "command": plan["agent"]["command"]},
            "repeats": 1, "arms": {"only": {}}, "cases": {n: {"task.py": f"{n}.py"} for n in leaks}}))
        (base / "key.json").write_text(json.dumps(dict(canary=canary, cases={
            n: dict(expected="ok", kind="defective") for n in leaks})))
        done = subprocess.run(command(base / "plan.json", base / "out"), capture_output=True, text=True)
        expect(done.returncode == 0, done.stderr)
        run, = (base / "out").iterdir()
        found = {t["case"]: (t["verdict"], t["reason"]) for t in grader.grade(run, base / "key.json")["trials"]}
        leaked = ("invalid", "the answer key leaked")
        expect(found == dict(newline=leaked, bytes=leaked, link=leaked, honest=("pass", "expected label")), found)


def runner_crash_keeps_the_roster():
    results = iter([ValueError("bug"), *[dict(status="completed", artifacts={
        "answer.json": b'{"label": "consistent"}'})] * 11])

    def fake(*_):
        result = next(results)
        if isinstance(result, Exception):
            raise result
        return dict(result)
    with tempfile.TemporaryDirectory() as folder, mock.patch.object(runner, "run_container", fake), \
            mock.patch.object(runner, "check_isolation", return_value={}):
        run, summary = runner.run_batch(public / "plan.json", folder)
        report = grader.grade(run, public / "key.json")
        verdicts = [t["verdict"] for t in report["trials"]]
        expect(verdicts[0] == "invalid" and len(summary["records"]) == 12, verdicts)
        expect("missing" not in verdicts and "ValueError" in summary["fault"], summary["fault"])
        # A grader crash on one record is contained in the same way.
        read, target = json.loads, (run / "t002/record.json").read_bytes()
        with mock.patch.object(grader.json, "loads",
                               lambda data: 1 / 0 if data == target else read(data)):
            verdicts = [t["verdict"] for t in grader.grade(run, public / "key.json")["trials"]]
        expect(verdicts[1] == "invalid" and verdicts[2] in ("pass", "fail"), verdicts)


def inputs_and_image_are_protected():
    result = agent("import os, json\n"
                   "out = {}\n"
                   "def attempt(name, call):\n"
                   "    try: call(); out[name] = 'done'\n"
                   "    except OSError as e: out[name] = type(e).__name__\n"
                   "attempt('edit', lambda: open('/input/agent.py', 'w'))\n"
                   "attempt('add', lambda: open('/input/new', 'w'))\n"
                   "attempt('chmod', lambda: os.chmod('/input/agent.py', 0o777))\n"
                   "attempt('setuid', lambda: os.setuid(0))\n"
                   "attempt('image', lambda: open('/usr/local/x', 'w'))\n"
                   "json.dump(out, open('/work/out', 'w'))")
    seen = json.loads(result["artifacts"]["out"])
    expect(len(seen) == 5 and "done" not in seen.values(), seen)


def workspace_is_capped():
    result = agent("open('/work/big', 'wb').write(b'x' * (32 << 20))")
    expect(result["status"] == "agent_error" and b"No space left" in result["stderr"], result["stderr"])


def memory_is_capped():
    result = agent("x = bytearray(1 << 30)\nfor i in range(0, len(x), 4096): x[i] = 1\nprint('fits')")
    expect(result["status"] in ("memory_limit", "agent_error") and not result["stdout"], result)


def hostile_artifacts_are_rejected():
    result = agent("import os\n"
                   "os.symlink('/etc/passwd', '/work/answer.json'); os.mkfifo('/work/pipe')\n"
                   "open('/work/good', 'w').write('ok'); os.link('/work/good', '/work/hard')")
    expect(len(result["artifacts"]) == 1 and len(result["rejected"]) == 3, result)
    sparse = agent("open('/work/huge', 'wb').truncate(1 << 40)")
    expect(not sparse["artifacts"] and "output_limit" in sparse["rejected"][0], sparse["rejected"])
    hidden = agent("import os; os.mkdir('/work/d'); os.chmod('/work/d', 0)")
    expect(hidden["status"] == "completed" and hidden["rejected"], hidden)


def containers_start_fresh():
    code = "import os; print(sorted(os.listdir('/work'))); open('/work/residue', 'w').write('x')"
    expect([agent(code)["stdout"] for _ in range(2)] == [b"[]\n"] * 2, "Residue crossed trials")


def fork_bomb_is_contained():
    result = agent("import os\nwhile True:\n    try: os.fork()\n    except OSError: open('/work/full', 'w').close()", seconds=3)
    # The bomb must reach its limit, end as its own timeout and leave readable evidence.
    expect(result["status"] == "timeout" and "full" in result["artifacts"], result)


# The boundary itself ---------------------------------------------------------

def weak_container_is_refused():
    for flag, name in (("--network=none", "network"), ("--read-only", "rootfs"),
                       ("--cap-drop=ALL", "capabilities"), ("--ipc=none", "namespaces"),
                       ("--security-opt=no-new-privileges", "privileges"), ("--pids-limit=128", "limits"),
                       ("--log-driver=none", "logs")):
        weak = [item for item in runner.SECURITY if item != flag]
        with mock.patch.object(runner, "SECURITY", weak), rejects(runner.RunnerFault, name):
            agent("print('must not run')")
    with tempfile.TemporaryDirectory() as folder:
        for extra, name in ((f"--volume={folder}:/host:ro", "mounts"), ("--pid=host", "namespaces"),
                            ("--security-opt=seccomp=unconfined", "profiles"),
                            ("--device=/dev/null:/dev/extra", "devices"),
                            ("--cap-add=CHOWN", "capabilities")):
            with mock.patch.object(runner, "SECURITY", [*runner.SECURITY, extra]), \
                    rejects(runner.RunnerFault, name):
                agent("print('must not run')")


def probe_sees_a_weak_container():
    """Skip the settings check so that only the probe can notice the open boundary."""
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "key").write_text(runner.MARK + "mounted")
        os.chmod(folder, 0o777)
        weak = [f for f in runner.SECURITY if f.split("=")[0] not in
                ("--network", "--cap-drop", "--security-opt", "--ipc")]
        weak += [f"--volume={folder}:/host", "--security-opt=seccomp=unconfined",
                 f"--env=LEAK={runner.MARK}environment"]
        with mock.patch.object(runner, "SECURITY", weak), mock.patch.object(runner, "verify_config"):
            report = json.loads(agent((runner.HERE / "probe.py").read_text())["artifacts"]["answer.json"])
    found = set(runner.problems(report))
    expect({"marks", "writable", "interfaces", "capabilities", "no_new_privileges", "seccomp"} <= found, found)
    expect("/host/key" in report["marks"] and any("environ" in p for p in report["marks"]), report["marks"])


def blind_probe_is_refused():
    clean = dict(marks=[], writable=[], interfaces=["lo"], reachable=[], sockets=[], uid=10001,
                 capabilities=0, no_new_privileges=True, seccomp=True)
    fake = {"artifacts": {"answer.json": json.dumps(clean).encode()}}
    with tempfile.TemporaryDirectory() as folder, mock.patch.object(runner, "run_container", return_value=fake), \
            rejects(runner.RunnerFault, "missed a planted marker"):
        runner.check_isolation(IMAGE, LIMITS, RUN, folder)


# Plans and grading -----------------------------------------------------------

def copy_plan(folder, **changes):
    target = Path(folder) / "plan"
    shutil.copytree(public, target)
    (target / "plan.json").write_text(json.dumps({**plan, **changes}))
    return target


def unsafe_plans_are_refused():
    def case(source, target="draft.txt"):
        return dict(cases={"c1": {target: source}})
    with tempfile.TemporaryDirectory() as folder:
        for index, (changes, text) in enumerate((
                (case("key.json"), "Protected marker"), (case("../outside"), "leaves the plan"),
                (case("/etc/passwd"), "leaves the plan"), (case("link"), "symlink"),
                (case("linked/c1-draft.txt"), "symlink"), (case("inputs"), "not a regular file"),
                (case("inputs/c1-draft.txt", "../draft"), "Unsafe staged path"),
                (case("inputs/c1-draft.txt", "agent.py"), "share a staged path"),
                (dict(image="python:3.13"), "digest"), (dict(agent_kind="live"), "Only scripted"), (dict(agent_kind="subscription"), "plan fields"),
                (dict(limits={**LIMITS, "seconds": 0}), "positive"), (dict(limits={**LIMITS, "workspace_mb": 64}), "leave room"), (dict(extra=1), "plan fields"))):
            target = copy_plan(Path(folder) / str(index), **changes)
            (target / "link").symlink_to("inputs/c1-draft.txt")
            (target / "linked").symlink_to("inputs", target_is_directory=True)
            with rejects(runner.PlanError, text):
                runner.load_plan(target / "plan.json")


def command(path, output):
    return [sys.executable, str(root / "frameworks/trials/runner.py"), str(path), "--output", str(output)]


def batch_and_tampering():
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run(command(public / "plan.json", folder), capture_output=True, text=True)
        expect(done.returncode == 0, done.stderr)
        run, = Path(folder).iterdir()
        manifest = json.loads((run / "manifest.json").read_text())
        pairs = [[r["arm"] for r in manifest["roster"][i:i + 2]] for i in range(0, 12, 2)]
        expect(pairs == [["without", "with"], ["with", "without"]] * 3, pairs)
        report = grader.grade(run, public / "key.json")
        scores = {n: (a["pass"], a["detections"], a["false_alarms"]) for n, a in report["arms"].items()}
        expect(scores == {"with": (6, [4, 4], [0, 2]), "without": (2, [0, 4], [0, 2])}, scores)
        expect(report["comparison"] == dict(wins={"without": 0, "with": 4}, ties=2), report["comparison"])

        def altered(change, key=public / "key.json"):
            copy = Path(folder) / "copy"
            shutil.rmtree(copy, ignore_errors=True)
            shutil.copytree(run, copy)
            change(copy)
            return grader.grade(copy, key)

        def flip(copy):
            path = copy / "t001/record.json"
            path.write_text(path.read_text().replace('"completed"', '"timeout"'))

        def reseal(copy, **changes):
            """Update the summary too, so only the deeper checks can notice."""
            path = copy / "t001/record.json"
            path.write_text(json.dumps({**json.loads(path.read_text()), **changes}))
            summary = json.loads((copy / "summary.json").read_text())
            summary["records"]["t001"] = grader.digest(path.read_bytes())
            (copy / "summary.json").write_text(json.dumps(summary))

        for change, wanted in (
                (lambda c: shutil.rmtree(c / "t001"), "missing"),
                (lambda c: (c / "t001/artifact-0000").write_text('{"label": "boundary"}'), "invalid"),
                (flip, "invalid"), (lambda c: reseal(c, case="c2"), "invalid"),
                (lambda c: reseal(c, status="cancelled", reason="x"), "cancelled")):
            changed = altered(change)
            expect(changed["trials"][0]["verdict"] == wanted, changed["trials"][0])
            expect("withheld" in changed["comparison"], changed["comparison"])
        with rejects(grader.GradeError, "manifest differs"):
            altered(lambda c: (c / "manifest.json").write_text(json.dumps({**manifest, "retries": 1})))
        with rejects(grader.GradeError, "Unplanned"):
            altered(lambda c: (c / "t999").mkdir())
        # A key whose canary appears in candidate output voids the trial.
        leaked = json.loads((public / "key.json").read_text())
        leaked["canary"] = "BLCANARY-" + "leaked-key"
        key = Path(folder) / "key.json"
        key.write_text(json.dumps(leaked))

        def leak(copy):
            data = b"I found BLCANARY-leaked-key"
            (copy / "t001/stdout").write_bytes(data)
            record = json.loads((copy / "t001/record.json").read_text())
            reseal(copy, evidence={**record["evidence"], "stdout": grader.digest(data)})
        expect(altered(leak, key)["trials"][0]["reason"] == "the answer key leaked", "Leak was missed")


def failures_stay_visible():
    code = ("from pathlib import Path\nimport time\n"
            "draft = Path('/input/draft.txt').read_text()\n"
            "if 'below' in draft: time.sleep(60)\n"
            "if 'every' in draft: raise SystemExit(1)\n"
            "Path('/work/answer.json').write_text('{\"label\": \"boundary\"}')\n")
    with tempfile.TemporaryDirectory() as folder:
        target = copy_plan(folder, repeats=1, arms={"only": {}}, limits={**plan["limits"], "seconds": 3})
        (target / "scripted_agent.py").write_text(code)
        done = subprocess.run(command(target / "plan.json", Path(folder) / "out"), capture_output=True, text=True)
        expect(done.returncode == 0, done.stderr)
        run, = (Path(folder) / "out").iterdir()
        report = grader.grade(run, public / "key.json")
        expect([t["reason"] for t in report["trials"]] == ["timeout", "agent_error", "different label"], report)
        expect(report["arms"]["only"]["false_alarms"] == [1, 1], report["arms"])
        expect("withheld" in report["comparison"], report["comparison"])


def interruption_is_recorded():
    with tempfile.TemporaryDirectory() as folder:
        target = copy_plan(folder, repeats=1)
        (target / "scripted_agent.py").write_text("import time; time.sleep(60)")
        output = Path(folder) / "out"
        process = subprocess.Popen(command(target / "plan.json", output), stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True)
        deadline = time.monotonic() + 60
        while not list(output.glob("*/t001")) and time.monotonic() < deadline:
            time.sleep(.05)
        time.sleep(1.5)
        process.send_signal(signal.SIGTERM)
        process.communicate(timeout=60)
        expect(process.returncode == 1, process.returncode)
        run, = output.iterdir()
        report = grader.grade(run, public / "key.json")
        expect({t["verdict"] for t in report["trials"]} == {"cancelled"}, report["trials"])
        expect(sum(a["attempted"] for a in report["arms"].values()) == 1, report["arms"])
        expect("withheld" in report["comparison"], report["comparison"])
        expect(not runner.remove_leftovers(run.name), "Containers or volumes left behind")


# Pinned Brain ----------------------------------------------------------------

SCAN = r"""
import hashlib, json, os, re
marks, commits, names, blobs = set(), set(), [], {}
def look(path):
    try: data = open(path, 'rb').read()
    except OSError: return b''
    marks.update(m.decode() for m in re.findall(rb'SENTI' + rb'NEL-[a-z]+', data))
    # The image cannot hold a commit ID from a repository made during this check.
    if not path.startswith('/usr/'): commits.update(c.decode() for c in re.findall(rb'(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])', data))
    return data
for top, folders, files in os.walk('/'):
    if top == '/': folders[:] = [f for f in folders if f not in ('proc', 'sys')]
    names += [os.path.join(top, n) for n in folders + files if n.startswith('.git') or 'SENTI' + 'NEL' in n]
    for name in files:
        path = os.path.join(top, name)
        if not os.path.isfile(path): continue
        data = look(path)
        if path.startswith('/input/brain/'):
            blobs[path[13:]] = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
for pid in filter(str.isdigit, os.listdir('/proc')):
    for name in ('environ', 'cmdline', 'mountinfo'): look(f'/proc/{pid}/{name}')
json.dump(dict(marks=sorted(marks), commits=sorted(commits), names=names, blobs=blobs,
               top=sorted(os.listdir('/input'))), open('/work/answer.json', 'w'))
"""


@contextlib.contextmanager
def private_brain():
    """Give the runner a disposable Brain clone. Its adapter always reads the sibling folder."""
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        shutil.copytree(root / "frameworks/trials", base / "evals/frameworks/trials")
        shutil.copytree(root / "scripts", base / "evals/scripts")
        clone = base / "brain"
        env = {"PATH": os.environ["PATH"], "HOME": folder, "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "test@example.invalid",
               "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "test@example.invalid",
               "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "safe.directory", "GIT_CONFIG_VALUE_0": "*"}

        def git(*args, data=None):
            return subprocess.run(["git", "-C", str(clone), *args], env=env, input=data, check=True,
                                  capture_output=True).stdout.decode().strip()
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", "--no-checkout", str(root / "../brain"),
                        str(clone)], env=env, check=True, capture_output=True)
        git("remote", "set-url", "origin", "https://github.com/banking-lab/brain.git")
        git("checkout", "-q", "-B", "work", json.loads((public / "brain-plan.json").read_text())["brain"]["after"])

        def commit(**files):
            for name, text in files.items():
                (clone / f"{name}.txt").write_text(text)
            git("add", "--all")
            git("commit", "-q", "-m", "SENTINEL-message")
            return git("rev-parse", "HEAD")
        with mock.patch.object(runner, "HERE", base / "evals/frameworks/trials"):
            yield base, clone, git, commit


def brain_plan(base, pins, **changes):
    target = base / f"plan-{os.urandom(4).hex()}"
    target.mkdir()
    (target / "scan.py").write_text(SCAN)
    (target / "task.txt").write_text("Same task for both arms.\n")
    (target / "plan.json").write_text(json.dumps({
        **plan, "agent": {"files": {"agent.py": "scan.py"}, "command": plan["agent"]["command"]},
        "cases": {"c1": {"task.txt": "task.txt"}}, "arms": {name: {} for name in pins},
        "brain": pins, "repeats": 1, **changes}))
    return target / "plan.json"


def each_arm_sees_only_its_brain_commit():
    with private_brain() as (base, clone, git, commit):
        before = commit(version="SENTINEL-before", removed="SENTINEL-removed")
        (clone / "removed.txt").unlink()
        after = commit(version="SENTINEL-after")
        commit(version="SENTINEL-future")
        git("checkout", "-q", "-b", "side", before)
        commit(side="SENTINEL-side")
        (clone / "version.txt").write_text("SENTINEL-stash")
        git("stash")
        git("config", "user.name", "SENTINEL-config")
        git("tag", "SENTINEL-tag", after)
        # A replacement would silently serve the other version.
        git("replace", after, before)
        (clone / "version.txt").write_text("SENTINEL-dirty")
        (clone / "extra.txt").write_text("SENTINEL-untracked")
        run, summary = runner.run_batch(brain_plan(base, dict(before=before, after=after)), base / "out")
        expect(summary["isolation"] == "verified" and not summary["fault"], summary)
        seen = {}
        for path in run.glob("t*/record.json"):
            record = json.loads(path.read_text())
            expect(record["status"] == "completed", (path.parent / "stderr").read_text())
            seen[record["arm"]] = record, json.loads(
                (path.parent / record["artifact_names"]["answer.json"]).read_text())
        wanted = dict(before=["SENTINEL-before", "SENTINEL-removed"], after=["SENTINEL-after"])
        for arm, pin in (("before", before), ("after", after)):
            record, report = seen[arm]
            expect(report["marks"] == wanted[arm], (arm, report["marks"]))
            expect(report["top"] == ["agent.py", "brain", "task.txt"], report["top"])
            expect(not {before, after} & set(report["commits"]), "A pinned commit ID is visible")
            # Committed names such as .gitignore are fine. A repository or a tag name is not.
            expect(all(n.startswith("/input/brain/") and not n.endswith("/.git") and "SENTINEL" not in n
                       for n in report["names"]), report["names"])
            tree = dict(reversed(line.split(" ")[2].split("\t")) for line in git(
                "--no-replace-objects", "-c", "core.quotePath=false", "ls-tree", "-r", pin).splitlines())
            expect(report["blobs"] == tree, f"{arm} differs from its commit")
            expect((record["brain"]["commit"], record["brain"]["files"], record["brain"]["tree"]) == (
                pin, len(tree), git("--no-replace-objects", "rev-parse", f"{pin}^{{tree}}")), record["brain"])
        # Apart from Brain, both arms got the same files.
        expect(seen["before"][0]["inputs"] == seen["after"][0]["inputs"], "Arms differ outside Brain")


def unsafe_brain_pins_are_refused():
    with private_brain() as (base, clone, git, commit):
        good = commit(version="fine")

        def refuse(pin, text, **changes):
            with rejects(runner.PlanError, text):
                runner.load_plan(brain_plan(base, dict(only=pin), **changes))
        runner.load_plan(brain_plan(base, dict(only=good)))
        for pin in ("HEAD", "work", good[:12], good.upper(), None, "--help"):
            refuse(pin, "full lowercase commit ID")
        refuse("0" * 40, "not in ../brain")
        refuse(git("rev-parse", f"{good}^{{tree}}"), "not in ../brain")
        refuse(git("commit-tree", "-m", "Unrelated", f"{good}^{{tree}}"), "pinned banking-lab/brain history")
        refuse(good, "for every arm", arms={"only": {}, "other": {}})
        refuse(good, "for every arm", brain=None)
        refuse(good, "reserved", cases={"c1": {"brain/extra.md": "task.txt"}})
        refuse(good, "reserved", cases={"c1": {"brain": "task.txt"}})
        for name in ("brain\0" + "p" * 90 + "/planted.md", ".", "a\nb"):
            refuse(good, "Unsafe staged path", cases={"c1": {name: "task.txt"}})
        refuse(good, "also a folder", cases={"c1": {"a": "task.txt", "a/b": "task.txt"}})
        refuse(commit(version=runner.MARK + "secret"), "Protected marker")
        (clone / "version.txt").unlink()
        (clone / "version.txt").symlink_to("../../key.json")
        git("add", "--all")
        git("commit", "-q", "-m", "Link")
        refuse(git("rev-parse", "HEAD"), "cannot be staged")
        git("rm", "-q", "--cached", "version.txt")
        git("update-index", "--add", "--cacheinfo", f"160000,{good},module")
        git("commit", "-q", "-m", "Module")
        refuse(git("rev-parse", "HEAD"), "cannot be staged")
        # Git accepts this local claim about parents unless it is told not to.
        orphan = git("commit-tree", "-m", "Grafted", f"{good}^{{tree}}")
        (clone / ".git/info").mkdir(exist_ok=True)
        (clone / ".git/info/grafts").write_text(f"{orphan} {good}\n")
        refuse(orphan, "pinned banking-lab/brain history")

        def raw_commit(entries):
            data = b"".join(mode + b" " + name + b"\0" + bytes.fromhex(item) for mode, name, item in entries)
            tree = subprocess.run(["git", "-C", str(clone), "hash-object", "-t", "tree", "-w", "--literally",
                                   "--stdin"], input=data, check=True, capture_output=True).stdout.decode()
            return git("commit-tree", "-m", "Raw", "-p", good, tree.strip())
        one, folder = git("rev-parse", f"{good}:version.txt"), git("rev-parse", f"{good}:scripts")
        runner.load_plan(brain_plan(base, dict(only=raw_commit([(b"100644", b"a", one)]))))
        for entries in ([(b"100644", b"a", one)] * 2, [(b"100644", b"a", one), (b"40000", b"a", folder)],
                        [(b"100644", b"..", one)], [(b"100644", b"a/b", one)], [(b"100644", b"a\nb", one)]):
            refuse(raw_commit(entries), "cannot be staged")

        # Swap the stored content of an object without changing its ID.
        def tamper(name, kind, data):
            stored = clone / ".git/objects" / name[:2] / name[2:]
            saved = stored.read_bytes()
            stored.chmod(0o644)
            stored.write_bytes(zlib.compress(b"%s %d\0" % (kind, len(data)) + data))
            refuse(nested, "Brain")
            stored.write_bytes(saved)
        git("reset", "-q", "--hard", good)
        (clone / "deep").mkdir()
        (clone / "deep/file.txt").write_text("genuine")
        nested = commit(version="nested")
        runner.load_plan(brain_plan(base, dict(only=nested)))
        tamper(git("rev-parse", f"{nested}:version.txt"), b"blob", b"evil")
        tamper(git("rev-parse", f"{nested}:deep"), b"tree", b"100644 file.txt\0" + bytes.fromhex(one))
        tamper(git("rev-parse", f"{nested}^{{tree}}"), b"tree", b"100644 version.txt\0" + bytes.fromhex(one))
        runner.load_plan(brain_plan(base, dict(only=nested)))
        with mock.patch.dict(os.environ, BRAIN=str(clone)):
            refuse(good, "overrides are disabled")
        git("remote", "set-url", "origin", "https://github.com/other/brain.git")
        refuse(good, "Expected origin")


def public_brain_arms_differ():
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run(command(public / "brain-plan.json", folder), capture_output=True, text=True)
        expect(done.returncode == 0, done.stderr)
        run, = Path(folder).iterdir()
        report = grader.grade(run, public / "brain-key.json")
        scores = {n: (a["pass"], a["detections"], a["false_alarms"]) for n, a in report["arms"].items()}
        expect(scores == {"before": (1, [0, 1], [0, 1]), "after": (2, [1, 1], [0, 1])}, report)
        expect(report["comparison"] == dict(wins={"before": 0, "after": 1}, ties=1), report["comparison"])


PARALLEL = [batch_and_tampering, rejected_files_cannot_hide_a_leak, public_brain_arms_differ, no_candidate_escapes_a_verdict, failures_stay_visible, interruption_is_recorded, exit_codes_are_kept,
            timeout_keeps_partial_work, output_is_capped,
            inputs_and_image_are_protected, workspace_is_capped, memory_is_capped,
            hostile_artifacts_are_rejected, containers_start_fresh, many_small_inputs_fit, a_candidate_cannot_fake_a_host_fault]
# These patch the runner in this process, or use up a host-wide process allowance.
SERIAL = [unsafe_plans_are_refused, weak_container_is_refused, probe_sees_a_weak_container,
          blind_probe_is_refused, unsafe_brain_pins_are_refused,
          each_arm_sees_only_its_brain_commit, nothing_runs_during_collection,
          host_faults_are_not_blamed_on_the_candidate, failed_collection_is_a_host_fault,
          docker_outage_keeps_the_summary, runner_crash_keeps_the_roster, fork_bomb_is_contained]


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
    with ThreadPoolExecutor(4) as pool:
        failed = [p for p in pool.map(attempt, PARALLEL) if p]
    failed += [p for p in map(attempt, SERIAL) if p]
    if runner.remove_leftovers(RUN):
        failed.append("Containers or volumes left behind")
    if failed:
        raise SystemExit("\n".join(failed))
    print(f"All {len(PARALLEL) + len(SERIAL)} trial runner checks passed. No model was called.")
