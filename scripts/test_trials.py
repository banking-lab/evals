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
                (dict(image="python:3.13"), "digest"), (dict(agent_kind="live"), "Only scripted"),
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


PARALLEL = [batch_and_tampering, no_candidate_escapes_a_verdict, failures_stay_visible, interruption_is_recorded, exit_codes_are_kept,
            timeout_keeps_partial_work, output_is_capped,
            inputs_and_image_are_protected, workspace_is_capped, memory_is_capped,
            hostile_artifacts_are_rejected, containers_start_fresh, a_candidate_cannot_fake_a_host_fault]
# These patch the runner in this process, or use up a host-wide process allowance.
SERIAL = [unsafe_plans_are_refused, weak_container_is_refused, probe_sees_a_weak_container,
          blind_probe_is_refused, nothing_runs_during_collection,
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
