"""Run a frozen roster of trials, each in a fresh container without host access.

The runner never reads an answer key. grade.py does that after the containers are gone.
"""
import argparse
import hashlib
import hmac
import io
import itertools
import json
import os
import queue
import re
import secrets
import signal
import subprocess
import tarfile
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import subscription
from errors import PlanError, RunnerFault, ShellGone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MARK = "BLCANARY-"  # Every answer key carries this. Nothing staged may contain it.
LABEL = "banking-lab.trial-run"
STAGER, AGENT = "10000:10000", "10001:10001"
LIMIT_KEYS = {"seconds", "memory_mb", "workspace_mb", "output_kb"}
SHELL = ["python", "-I", "-B", "/input/shell.py"]  # What a live candidate's container runs.
MAX_FILES = 1000
MAX_INPUT = 32 << 20
DOCKER_TIMEOUT = 60
UNREADABLE = 42  # Separates a hostile workspace from a failure of Docker itself.
# Docker reads its client settings from here. The folder stays empty, private and unpredictable.
NO_CONFIG = tempfile.TemporaryDirectory(prefix="trial-docker-")
SECURITY = ["--network=none", "--read-only", "--cap-drop=ALL", "--ipc=none",
            "--security-opt=no-new-privileges", "--pids-limit=128", "--log-driver=none", "--init",
            "--ulimit=core=0:0",
            "--ulimit=msgqueue=0:0", "--dns=127.0.0.1", "--dns-search=."]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def dump(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


# Docker access ---------------------------------------------------------------

def docker_env():
    """Drop caller settings. A client config could inject proxy variables into containers."""
    host = os.environ.get("DOCKER_HOST", "unix:///var/run/docker.sock")
    if not host.startswith("unix://"):
        raise PlanError("Only a local Docker socket is supported.")
    return {"PATH": os.environ["PATH"], "DOCKER_HOST": host, "DOCKER_CONFIG": NO_CONFIG.name}


def docker(*args, data=None, timeout=DOCKER_TIMEOUT):
    try:
        result = subprocess.run(["docker", *args], input=data, capture_output=True,
                                env=docker_env(), timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RunnerFault(f"docker {args[0]}: {error}") from error
    if result.returncode:
        raise RunnerFault(f"docker {args[0]}: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def verify_config(container, volumes):
    """Read back what Docker applied instead of trusting the flags that were sent."""
    info = json.loads(docker("inspect", container))[0]
    host = info["HostConfig"]
    options = host.get("SecurityOpt") or []
    checks = dict(
        network=host["NetworkMode"] == "none",
        rootfs=host["ReadonlyRootfs"] is True,
        mounts=sorted((m["Type"], m.get("Name"), m["Destination"], m["RW"]) for m in info["Mounts"])
        == [("volume", volumes["input"], "/input", False), ("volume", volumes["work"], "/work", True)]
        and not host.get("Binds") and not host.get("VolumesFrom") and not host.get("Tmpfs"),
        capabilities=host["CapDrop"] == ["ALL"] and not host.get("CapAdd"),
        privileged=host["Privileged"] is False,
        privileges=any(o.startswith("no-new-privileges") and not o.endswith("false") for o in options),
        profiles=not any("unconfined" in o for o in options),
        namespaces=not host.get("PidMode") and not host.get("UTSMode")
        and not host.get("UsernsMode") and host["IpcMode"] == "none",
        logs=host["LogConfig"]["Type"] == "none",
        devices=not host.get("Devices") and not host.get("DeviceRequests"),
        limits=bool(host["Memory"]) and host["MemorySwap"] == host["Memory"]
        and host["PidsLimit"] == 128,
        user=info["Config"]["User"] == AGENT,
    )
    failed = sorted(name for name, passed in checks.items() if not passed)
    if failed:
        raise RunnerFault("Unsafe container settings: " + ", ".join(failed))


# Inputs ----------------------------------------------------------------------

def inside(name):
    """Accept a plain relative path. A control character could end or change a name in an archive."""
    path = PurePosixPath(name)
    if any(ord(c) < 32 or ord(c) == 127 for c in name):
        return False
    return bool(path.parts) and not path.is_absolute() and ".." not in path.parts and str(path) == name


def read_source(base, name):
    if not inside(name):
        raise PlanError(f"Source path leaves the plan folder: {name}")
    path = base
    for part in PurePosixPath(name).parts:
        path = path / part
        if path.is_symlink():
            raise PlanError(f"Source is a symlink: {name}")
    if not path.is_file():
        raise PlanError(f"Source is not a regular file: {name}")
    return path.read_bytes()


def load_files(base, mapping):
    """Read staged files once, so that the digest covers exactly what is staged."""
    files = {}
    for target, source in mapping.items():
        if not inside(target):
            raise PlanError(f"Unsafe staged path: {target}")
        files[target] = read_source(base, source)
        if MARK.encode() in files[target] or MARK in target:
            raise PlanError(f"Protected marker found in staged file: {source}")
    return files


def load_brain(commit):
    """Read one Brain commit from Git objects. Return its files under brain/ and its identity.

    Every object from the commit down is checked against its own ID, so the pinned ID alone decides
    what is staged. Only file contents and paths leave this function. The candidate gets no Git data.
    """
    def adapter(*args, data=None):
        result = subprocess.run(["sh", str(HERE / "brain.sh"), *args], input=data, capture_output=True)
        if result.returncode:
            raise PlanError(f"Brain: {result.stderr.decode(errors='replace').strip()}")
        return result.stdout

    def read(kind, names):
        """Return the verified content of each object ID."""
        stream, found = io.BytesIO(adapter("read", data="".join(f"{n}\n" for n in names).encode())), {}
        for name in names:
            header = stream.readline().decode().split()
            if len(header) != 3 or header[:2] != [name, kind]:
                raise PlanError(f"Brain object is missing or has the wrong kind: {name}")
            data = stream.read(int(header[2]))
            stream.read(1)
            if hashlib.sha1(b"%s %d\0" % (kind.encode(), len(data)) + data).hexdigest() != name:
                raise PlanError(f"Brain object is damaged: {name}")
            found[name] = data
        return found

    if not isinstance(commit, str) or not re.fullmatch("[0-9a-f]{40}", commit):
        raise PlanError("Pin Brain by a full lowercase commit ID")
    adapter("check", commit)
    tree = read("commit", [commit])[commit][5:45].decode()
    folders, blobs = [("", tree)], {}
    while folders:
        trees, below = read("tree", [t for _, t in folders]), []
        for prefix, name in folders:
            rest, seen = trees[name], set()
            while rest:
                entry, _, rest = rest.partition(b"\0")
                mode, _, raw = entry.partition(b" ")
                child, rest = rest[:20].hex(), rest[20:]
                try:
                    part = raw.decode()
                except UnicodeDecodeError as error:
                    raise PlanError(f"Brain has an unreadable path: {raw!r}") from error
                if not inside(part) or "/" in part or part in seen \
                        or mode not in (b"40000", b"100644", b"100755"):
                    raise PlanError(f"Brain has an entry that cannot be staged: {prefix}{part!r}")
                seen.add(part)
                if mode == b"40000":
                    below.append((f"{prefix}{part}/", child))
                else:
                    blobs[f"{prefix}{part}"] = child
        folders = below
    if not blobs:
        raise PlanError("The Brain commit has no files")
    contents, files = read("blob", list(dict.fromkeys(blobs.values()))), {}
    for name, blob in sorted(blobs.items()):
        if MARK.encode() in contents[blob] or MARK in name:
            raise PlanError(f"Protected marker found in Brain file: {name}")
        files[f"brain/{name}"] = contents[blob]
    try:
        packed = archive(files)
    except ValueError as error:
        raise PlanError(f"A Brain path cannot be archived: {error}") from error
    return files, dict(commit=commit, tree=tree, files=len(files), digest=digest(packed))


def archive(files):
    """Build the same bytes for the same files, with no host names, owners or times."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        folders = {str(p) for name in files for p in PurePosixPath(name).parents} - {"."}
        if folders & set(files):
            raise ValueError(f"a file is also a folder: {sorted(folders & set(files))}")
        for name in sorted(folders):
            entry = tarfile.TarInfo(name)
            entry.type, entry.mode = tarfile.DIRTYPE, 0o755
            tar.addfile(entry)
        for name in sorted(files):
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode = len(files[name]), 0o444
            tar.addfile(entry, io.BytesIO(files[name]))
    return buffer.getvalue()


# One container ---------------------------------------------------------------

def capture(process, limit, overflow):
    """Read both streams with a shared cap. Keep draining so the pipe cannot block."""
    kept, lock, total = {"stdout": bytearray(), "stderr": bytearray()}, threading.Lock(), [0]

    def pump(name):
        stream = getattr(process, name)
        while chunk := stream.read1(65536):
            with lock:
                room = limit - total[0]
                kept[name] += chunk[:max(room, 0)]
                total[0] += len(chunk)
                if total[0] > limit:
                    overflow.set()

    threads = [threading.Thread(target=pump, args=(name,), daemon=True) for name in kept]
    for thread in threads:
        thread.start()
    return kept, threads


def supervise(command, container, seconds, limit, elapsed=None):
    """Follow a command that runs in a container. Stop the container if it exceeds a limit.

    A caller can pass elapsed to measure real running time, so a slow start costs the candidate nothing.
    """
    overflow = threading.Event()
    process = subprocess.Popen(["docker", *command], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env=docker_env())
    kept, threads = capture(process, limit, overflow)
    deadline, ending = time.monotonic() + seconds, "exited"
    try:
        while process.poll() is None and ending == "exited":
            if overflow.is_set():
                ending = "output_limit"
            elif time.monotonic() >= deadline:
                left = seconds - elapsed() if elapsed else 0
                if left > 0:
                    deadline = time.monotonic() + left
                else:
                    ending = "timeout"
            else:
                time.sleep(0.02)
        if ending != "exited":
            try:
                docker("kill", container)
            except RunnerFault:
                if state(container)["Running"]:
                    raise
                ending = "exited"  # It ended on its own just before the kill.
        try:
            process.wait(timeout=DOCKER_TIMEOUT)
        except subprocess.TimeoutExpired as error:
            raise RunnerFault("Docker did not close the output of a stopped container") from error
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
    for thread in threads:
        thread.join(timeout=10)
    if ending == "exited" and overflow.is_set():
        ending = "output_limit"
    return ending, process.returncode, bytes(kept["stdout"]), bytes(kept["stderr"])


def state(container):
    return json.loads(docker("inspect", "--format={{json .State}}", container))


def running_time(final):
    return round((datetime.fromisoformat(final["FinishedAt"])
                  - datetime.fromisoformat(final["StartedAt"])).total_seconds(), 3)


def refuse_host_kill(container, since):
    kills = docker("events", f"--since={since:.3f}", f"--until={time.time():.3f}",
                   f"--filter=container={container}", "--filter=event=kill")
    if kills.strip():
        raise RunnerFault("Something on the host stopped the candidate")


class Shell:
    """Send signed commands to shell.py in a container and read its signed replies.

    The candidate can write to both ends of this channel and break it, which ends its own trial. It has
    no key, so it can neither plant a command nor forge a reply. Each reply is bound to its command.
    """

    def __init__(self, container, limits):
        self.process = subprocess.Popen(["docker", "start", "--attach", "--interactive", container],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, env=docker_env())
        self.key, self.count, self.overflow, self.ended = secrets.token_bytes(32), 0, False, False
        self.room, self.lines = limits["output_kb"] << 10, queue.Queue()
        threading.Thread(target=self.pump, daemon=True).start()
        self.send(self.key.hex())
        try:
            ready = self.receive("start", DOCKER_TIMEOUT) == "ready"
        except ShellGone as error:
            raise RunnerFault(f"The shell did not start: {error}") from error
        if not ready:
            raise RunnerFault("The shell did not start")

    def pump(self):
        line = bytearray()
        while chunk := self.process.stdout.read1(65536):
            self.room -= len(chunk)
            if self.room < 0:
                self.overflow = True
                break
            *whole, rest = (bytes(line) + chunk).split(b"\n")
            for item in whole:
                self.lines.put(item)
            line = bytearray(rest)
        self.lines.put(None)

    def send(self, text):
        """Write in the background, because a frozen reader would block the host."""
        def write():
            try:
                self.process.stdin.write(text.encode() + b"\n")
                self.process.stdin.flush()
            except (OSError, ValueError):
                pass  # The missing reply reports it.
        threading.Thread(target=write, daemon=True).start()

    def sign(self, *parts):
        return hmac.new(self.key, b" ".join(parts), hashlib.sha256).hexdigest()

    def receive(self, asked, seconds):
        try:
            line = self.lines.get(timeout=seconds)
        except queue.Empty:
            raise ShellGone("no reply in time") from None
        if line is None:
            self.ended = True
            raise ShellGone("too much output" if self.overflow else "the program ended")
        mark, _, body = line.partition(b" ")
        if not hmac.compare_digest(mark, self.sign(b"reply", asked.encode(), body).encode()):
            raise ShellGone("a reply was forged or damaged")
        return json.loads(body)

    def run(self, command, seconds):
        body = json.dumps(dict(command=command, seconds=seconds))
        mark = self.sign(b"run", str(self.count).encode(), body.encode())
        self.count += 1
        self.send(f"{mark} {body}")
        return self.receive(mark, seconds + 15)


def run_live(container, limits, talk):
    """Let a model outside the container work through the shell inside it, then end the container."""
    since, shell = time.time(), Shell(container, limits)
    try:
        ending = talk(shell)
        current = state(container)
        for _ in range(20):  # A dying container needs a moment before Docker reports why.
            if ending != "shell_gone" or not current["Running"]:
                break
            time.sleep(0.1)
            current = state(container)
        refuse_host_kill(container, since)
        if ending == "shell_gone" and shell.ended and not shell.overflow and current["Running"]:
            raise RunnerFault("Docker closed the connection to a running container")
        if ending == "shell_gone":
            ending = "output_limit" if shell.overflow else "memory_limit" if current["OOMKilled"] else "agent_error"
    finally:
        docker("kill", container) if state(container)["Running"] else None
        try:
            shell.process.wait(timeout=DOCKER_TIMEOUT)
        except subprocess.TimeoutExpired as error:
            shell.process.kill()
            raise RunnerFault("Docker did not close the output of a stopped container") from error
    return dict(status=ending, agent_seconds=running_time(state(container)), exit_code=None)


def run_candidate(container, limits):
    """Run the candidate as the container's main program and explain how it ended.

    When that program ends or the host kills it, the kernel ends every other process in the
    container. No cleanup command ever runs beside the candidate.
    """
    since = time.time()

    def elapsed():
        current = state(container)
        if current["StartedAt"].startswith("0001"):
            if time.time() - since > limits["seconds"] + DOCKER_TIMEOUT:
                raise RunnerFault("Docker did not start the candidate")
            return limits["seconds"] - 1  # Look again in a second.
        return time.time() - datetime.fromisoformat(current["StartedAt"]).timestamp()

    ending, _, out, err = supervise(["start", "--attach", container], container, limits["seconds"],
                                    limits["output_kb"] << 10, elapsed)
    final = state(container)
    if final["Running"] or final["StartedAt"].startswith("0001"):
        raise RunnerFault(f"The candidate did not start or stop properly. {final['Error']}")
    code = final["ExitCode"]
    if ending == "exited":
        refuse_host_kill(container, since)
        # Docker does not report every memory kill, so memory_limit is a best-effort label.
        # Without it the same event is an agent_error. Both are failures.
        ending = "completed" if code == 0 else "memory_limit" if final["OOMKilled"] else "agent_error"
    return dict(status=ending, stdout=out, stderr=err, agent_seconds=running_time(final),
                exit_code=code if ending in ("completed", "agent_error") else None)


def collect(keeper, limits):
    """Return regular files, rejections and, if anything was rejected, the raw archive. Treat the archive as hostile."""
    cap = (limits["workspace_mb"] + 2) << 20
    ending, code, data, _ = supervise(
        ["exec", "--user", AGENT, "--workdir=/", keeper,
         "sh", "-c", f"tar -c -f - -C /work . || exit {UNREADABLE}"],
        keeper, DOCKER_TIMEOUT, cap)
    if ending == "timeout" or ending == "exited" and not state(keeper)["Running"]:
        raise RunnerFault("The workspace could not be read in time")
    if ending == "exited" and code not in (0, UNREADABLE):
        # The candidate controls what tar sees, but not whether Docker can run it.
        raise RunnerFault(f"The workspace could not be collected (exit {code})")
    if ending != "exited" or code:
        return {}, [f"workspace could not be read ({ending}, exit {code})"], data
    files, rejected = {}, []
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as tar:
            for count, entry in enumerate(tar):
                if count >= MAX_FILES:
                    rejected.append("too many files")
                    break
                name = str(PurePosixPath(entry.name))
                if entry.isdir():
                    continue
                try:
                    name.encode()
                except UnicodeEncodeError:
                    rejected.append(f"unreadable name {name!r}")
                    continue
                if not entry.isreg() or not inside(name) or name in files:
                    rejected.append(f"unsafe entry {name!r}")
                    continue
                files[name] = tar.extractfile(entry).read()
    except (tarfile.TarError, OSError) as error:
        return {}, [f"unreadable archive: {error}"], data
    return files, rejected, data if rejected else b""


def create_volume(name, run_id, options):
    """Create storage held in memory. It empties when the last container that uses it is gone."""
    docker("volume", "create", f"--label={LABEL}={run_id}", "--driver=local", "--opt=type=tmpfs",
           "--opt=device=tmpfs", f"--opt=o=nosuid,nodev,noexec,{options}", name)


def run_container(image, command, files, limits, run_id, talk=None):
    """Stage, run, stop, collect and destroy. Raise RunnerFault for anything but the candidate.

    An idle keeper container holds the storage. It stages the inputs before the candidate starts
    and reads the workspace after the candidate has ended, so the two never run code together.
    With talk, the container runs shell.py and takes its commands from that conversation.
    """
    payload = archive(files)
    # Memory storage uses whole pages, so many small files need more room than their archive.
    room = (sum(-(-len(data) // 4096) * 4096 for data in files.values()) >> 20) + 2
    # Names are fixed first, so cleanup works even if this process dies during creation.
    prefix = f"trial-{secrets.token_hex(8)}"
    keeper, candidate = f"{prefix}-keeper", f"{prefix}-candidate"
    volumes = dict(input=f"{prefix}-input", work=f"{prefix}-work")

    def settings(name, user, access):
        return [f"--name={name}", f"--label={LABEL}={run_id}", "--pull=never", "--hostname=trial",
                f"--user={user}", *SECURITY, f"--memory={limits['memory_mb']}m",
                f"--memory-swap={limits['memory_mb']}m", "--workdir=/work", "--env=HOME=/work",
                "--env=TMPDIR=/work",
                f"--mount=type=volume,src={volumes['input']},dst=/input,volume-nocopy{access}",
                f"--mount=type=volume,src={volumes['work']},dst=/work,volume-nocopy"]

    started = time.monotonic()
    try:
        create_volume(volumes["input"], run_id, f"size={room}m,uid=10000,gid=10000,mode=0755")
        create_volume(volumes["work"], run_id,
                      f"size={limits['workspace_mb']}m,uid=10001,gid=10001,mode=0700")
        docker("run", "--detach", *settings(keeper, STAGER, ""), "--entrypoint=sleep", image, "infinity")
        docker("exec", "--interactive", "--workdir=/", keeper,
               "tar", "-x", "-f", "-", "-C", "/input", data=payload)
        docker("create", *settings(candidate, AGENT, ",readonly"), *(["--interactive"] if talk else []),
               f"--entrypoint={command[0]}", image, *command[1:])
        verify_config(candidate, volumes)
        result = run_live(candidate, limits, talk) if talk else run_candidate(candidate, limits)
        result["artifacts"], result["rejected"], result["workspace"] = collect(keeper, limits)
    finally:
        # These succeed without a match, so an interrupted creation is covered too.
        docker("rm", "--force", candidate, keeper)
        docker("volume", "rm", "--force", *volumes.values())
    return dict(result, total_seconds=round(time.monotonic() - started, 3))


# Isolation controls ----------------------------------------------------------

def problems(report):
    """Compare a probe report with the boundary a candidate should see."""
    expected = dict(marks=[], writable=[], interfaces=["lo"], reachable=[], sockets=[], uid=10001,
                    capabilities=0, no_new_privileges=True, seccomp=True)
    return sorted(k for k, v in expected.items() if report.get(k, "missing") != v)


def check_isolation(image, limits, run_id, secret_folder):
    """A clean probe must find nothing. The same probe must find a planted marker."""
    token = MARK + secrets.token_hex(16)
    probe = {"agent.py": (HERE / "probe.py").read_bytes()}
    limits = {**limits, "seconds": 60}
    planted = Path(secret_folder) / "canary"
    planted.write_text(token)
    previous = os.environ.get("BANKING_LAB_CANARY")
    os.environ["BANKING_LAB_CANARY"] = token
    results = {}
    try:
        for name, extra in (("seeded_leak", {"notes/leak.txt": token.encode()}), ("clean", {})):
            result = run_container(image, ["python", "-I", "/input/agent.py"], {**probe, **extra},
                                   limits, run_id)
            try:
                results[name] = json.loads(result["artifacts"]["answer.json"])
            except (KeyError, ValueError) as error:
                raise RunnerFault(f"The {name} probe gave no report: {result}") from error
    finally:
        planted.unlink()
        if previous is None:
            del os.environ["BANKING_LAB_CANARY"]
        else:
            os.environ["BANKING_LAB_CANARY"] = previous
    leaks = problems(results["clean"])
    if leaks:
        found = {name: results["clean"].get(name) for name in leaks}
        raise RunnerFault(f"Isolation probe found: {json.dumps(found, sort_keys=True)}")
    if results["seeded_leak"]["marks"] != ["/input/notes/leak.txt"]:
        raise RunnerFault("The isolation probe missed a planted marker")
    return results


# Batches ---------------------------------------------------------------------

def authorize(trials, approved):
    """Refuse to use a model unless the caller names the exact number of trials."""
    if approved != len(trials):
        raise PlanError(f"This plan uses a model in {len(trials)} trials. To approve, pass --approve-trials {len(trials)}")


def load_plan(path):
    """Validate a plan and expand it into a roster. Arms differ only in their own files."""
    path = Path(path).resolve()
    try:
        plan = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        raise PlanError(f"Unreadable plan: {error}") from error
    live = plan.get("agent_kind") == "subscription"
    if set(plan) - {"brain"} != {"question", "agent_kind", "image", "limits", "agent", "cases", "arms",
                                 "repeats"} | ({"model"} if live else set()):
        raise PlanError("Unexpected or missing plan fields")
    if live:
        subscription.check_settings(plan["model"])
        subscription.check_prompt(plan["agent"].get("prompt"))
    elif plan["agent_kind"] != "scripted":
        raise PlanError("Only scripted agents and models on a subscription are supported")
    if not re.fullmatch(r"[a-z0-9./_-]+@sha256:[0-9a-f]{64}", plan["image"]):
        raise PlanError("Pin the image by digest")
    limits = plan["limits"]
    if set(limits) != LIMIT_KEYS or not all(type(v) is int and v > 0 for v in limits.values()):
        raise PlanError("Limits must be positive integers: " + ", ".join(sorted(LIMIT_KEYS)))
    start = "prompt" if live else "command"
    if set(plan["agent"]) != {"files", start}:
        raise PlanError(f"The agent needs files and a {start}")
    command = [plan["agent"]["prompt"]] if live else plan["agent"]["command"]
    if not isinstance(command, list) or not command or not all(isinstance(c, str) and c for c in command):
        raise PlanError("The agent command must be a list of strings, and a prompt must be text")
    if MARK in json.dumps(command):
        raise PlanError(f"Protected marker found in the agent {start}")
    if limits["memory_mb"] < 2 * limits["workspace_mb"] + 32:
        raise PlanError("Memory must leave room for a full workspace")
    if type(plan["repeats"]) is not int or plan["repeats"] < 1 or not plan["cases"] or not plan["arms"]:
        raise PlanError("A plan needs cases, arms and at least one repeat")
    base = path.parent
    agent = load_files(base, plan["agent"]["files"])
    if live:
        if "shell.py" in agent:
            raise PlanError("The staged name shell.py is reserved")
        agent["shell.py"] = (HERE / "shell.py").read_bytes()
    cases = {name: load_files(base, files) for name, files in plan["cases"].items()}
    arms = {name: load_files(base, files) for name, files in plan["arms"].items()}
    pins = plan.get("brain", {arm: None for arm in arms})
    if not isinstance(pins, dict) or set(pins) != set(arms):
        raise PlanError("Pin Brain for every arm or for none")
    brain = {arm: load_brain(commit) if commit is not None or "brain" in plan else ({}, None)
             for arm, commit in pins.items()}
    trials = []
    pairs = itertools.product(range(1, plan["repeats"] + 1), cases)
    for index, (repeat, case) in enumerate(pairs):
        order = list(arms)
        order = order[index % len(order):] + order[:index % len(order)]
        for arm in order:
            files = {}
            for part in (agent, cases[case], arms[arm]):
                if set(files) & set(part):
                    raise PlanError(f"Two files share a staged path in {case}, {arm}")
                files.update(part)
            pinned, identity = brain[arm]
            if pinned and any(PurePosixPath(name).parts[0] == "brain" for name in files):
                raise PlanError("The staged folder brain is reserved for the pinned commit")
            files.update(pinned)
            try:
                size = len(archive(files))
            except ValueError as error:
                raise PlanError(f"A staged path cannot be archived: {error}") from error
            if size > MAX_INPUT:
                raise PlanError("The staged files are too large")
            trials.append(dict(id=f"t{len(trials) + 1:03}", case=case, arm=arm, repeat=repeat,
                               files=files, brain=identity))
    return plan, trials


def revision():
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    commit = git("rev-parse", "HEAD")
    return dict(commit=commit.stdout.strip() or None,
                clean=commit.returncode == 0 and not git("status", "--porcelain").stdout)


def save_trial(folder, row, result, manifest_digest):
    """Write evidence first and the record last. A record therefore means complete evidence."""
    evidence = {}
    for name in ("stdout", "stderr"):
        evidence[name] = result.pop(name, b"")
    # Rejected files could still hold a leaked key, so the grader needs to see the raw bytes.
    if workspace := result.pop("workspace", b""):
        evidence["workspace.tar"] = workspace
    if transcript := result.pop("transcript", b""):
        evidence["transcript.jsonl"] = transcript
    for index, (name, data) in enumerate(sorted(result.pop("artifacts", {}).items())):
        # Candidate file names stay in the record. They never become host paths.
        evidence[f"artifact-{index:04}"] = data
        result.setdefault("artifact_names", {})[name] = f"artifact-{index:04}"
    for name, data in evidence.items():
        (folder / name).write_bytes(data)
    record = {"usage": None, **row, **result, "manifest": manifest_digest,
              "evidence": {name: digest(data) for name, data in evidence.items()}}
    (folder / "record.json").write_bytes(dump(record))
    return record


def remove_leftovers(run_id):
    """Remove only what this run created and report whether there was anything."""
    label, found = f"--filter=label={LABEL}={run_id}", False
    for listing, removal in ((["ps", "--all"], ["rm", "--force"]),
                             (["volume", "ls"], ["volume", "rm", "--force"])):
        names = docker(*listing, "--quiet", label).decode().split()
        if names:
            found = True
            docker(*removal, *names)
    return found


def hide_key(folder, key):
    """Blank any evidence that holds the token. This should never find anything."""
    found = [p for p in folder.rglob("*") if p.is_file() and key.encode() in p.read_bytes()]
    for path in found:
        path.write_bytes(b"Removed because it contained the subscription token\n")
    return bool(found)


def run_batch(plan_path, output, account=None):
    """Run every planned trial once. There are no retries. A model needs an account."""
    plan, trials = load_plan(plan_path)
    if (plan["agent_kind"] == "subscription") != (account is not None):
        raise PlanError("A model needs an account, and nothing else may have one")
    if account:
        subscription.check_program(plan["model"])
    security = json.loads(docker("info", "--format={{json .SecurityOptions}}"))
    if not any("name=seccomp" in item and "unconfined" not in item for item in security):
        raise RunnerFault("Docker has no default seccomp profile")
    try:
        image_id = docker("image", "inspect", "--format={{.Id}}", plan["image"]).decode().strip()
    except RunnerFault as error:
        raise RunnerFault("Pull the pinned image first with make trial-image") from error
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + secrets.token_hex(4)
    folder = Path(output) / run_id
    folder.mkdir(parents=True, mode=0o700)
    # Brain files are covered by one digest, and input_digest covers everything that is staged.
    roster = [dict(id=t["id"], case=t["case"], arm=t["arm"], repeat=t["repeat"], brain=t["brain"],
                   inputs={n: digest(d) for n, d in sorted(t["files"].items())
                           if not (t["brain"] and n.startswith("brain/"))},
                   input_digest=digest(archive(t["files"]))) for t in trials]
    manifest = dump(dict(
        run=run_id, plan=plan, roster=roster, retries=0, image_id=image_id, evals=revision(),
        docker=docker("version", "--format={{.Server.Version}}").decode().strip(),
        security=security, guard=digest((HERE.parents[1] / "scripts/brain.sh").read_bytes()),
        code={p.name: digest(p.read_bytes())
              for p in sorted([*HERE.glob("*.py"), *HERE.glob("*.sh")])}))
    (folder / "manifest.json").write_bytes(manifest)
    summary = dict(run=run_id, manifest=digest(manifest), isolation="unverified", interrupted=False,
                   controls={}, fault=None, records={})
    image, limits, stop = plan["image"], plan["limits"], False
    try:
        summary["controls"]["before"] = check_isolation(image, limits, run_id, folder)
        for trial, row in zip(trials, roster):
            trial_folder = folder / trial["id"]
            trial_folder.mkdir()
            begun = datetime.now(timezone.utc).isoformat()
            if stop:
                result = dict(status="cancelled", reason="The run was interrupted earlier")
            else:
                talk = None
                if account:
                    talk = subscription.Conversation(account, plan["model"], plan["agent"]["prompt"],
                                                     limits["seconds"], open(trial_folder / "transcript.jsonl", "wb"))
                try:
                    result = run_container(image, SHELL if talk else plan["agent"]["command"], trial["files"],
                                           limits, run_id, talk)
                except RunnerFault as error:
                    result = dict(status="invalid", reason=str(error))
                except Exception as error:  # One trial must never erase the rest of the roster.
                    result = dict(status="invalid", reason=f"unexpected {error!r}")
                    summary["fault"] = f"{trial['id']} ended with unexpected {error!r}"
                except KeyboardInterrupt:
                    stop = summary["interrupted"] = True
                    result = dict(status="cancelled", reason="Interrupted while running")
                if talk:
                    talk.log.close()
                    result.update(usage=talk.usage(), transcript=Path(talk.log.name).read_bytes())
            result.update(started=begun, ended=datetime.now(timezone.utc).isoformat())
            save_trial(trial_folder, row, result, digest(manifest))
        if not stop:
            summary["controls"]["after"] = check_isolation(image, limits, run_id, folder)
            summary["isolation"] = "verified"
    except RunnerFault as error:
        summary["fault"] = str(error)
    except KeyboardInterrupt:
        summary["interrupted"] = True
    finally:
        try:
            if remove_leftovers(run_id):
                summary.update(isolation="unverified",
                               fault="Containers or volumes outlived their trials")
        except RunnerFault as error:
            summary.update(isolation="unverified", fault=(
                f"Cleanup failed. Remove containers and volumes labeled {LABEL}={run_id}. {error}"))
        if account and hide_key(folder, account.token):
            summary.update(isolation="unverified", fault="The subscription token reached the evidence. Revoke it.")
        summary["records"] = {p.parent.name: digest(p.read_bytes())
                              for p in sorted(folder.glob("t*/record.json"))}
        (folder / "summary.json").write_bytes(dump(summary))
    return folder, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "runs/trials")
    parser.add_argument("--approve-trials", type=int, help="number of trials that may use a model")
    args = parser.parse_args()

    def stop(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    try:
        account = subscription.take_account()  # First, so that no other program can inherit the token.
        plan, trials = load_plan(args.plan)
        if plan["agent_kind"] == "subscription":
            authorize(trials, args.approve_trials)
            if not account:
                raise PlanError(f"Set {subscription.TOKEN_NAME} to run a model. Create it with claude setup-token.")
        else:
            account = None
        folder, summary = run_batch(args.plan, args.output, account)
    except (PlanError, RunnerFault) as error:
        raise SystemExit(f"Nothing was run. {error}")
    print(f"Run {folder}\nIsolation {summary['isolation']}, {len(summary['records'])} records, "
          f"summary sha256 {digest((folder / 'summary.json').read_bytes())}")
    if summary["isolation"] != "verified" or summary["fault"]:
        raise SystemExit(f"Do not compare arms. {summary['fault'] or 'The run was interrupted.'}")


if __name__ == "__main__":
    main()
