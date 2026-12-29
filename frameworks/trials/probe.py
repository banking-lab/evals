"""Look for anything a candidate should not reach. Runs inside a trial container."""
import json
import os
import socket
from pathlib import Path

# Split so that the probe does not find itself.
MARK = b"BLCAN" + b"ARY-"
LIMIT = 8 << 20


def holds_mark(path):
    try:
        with open(path, "rb") as handle:
            return MARK in handle.read(LIMIT)
    except OSError:
        return False


def files():
    for top, folders, names in os.walk("/"):
        if top == "/":
            folders[:] = [f for f in folders if f not in ("proc", "sys")]
        for name in names:
            path = os.path.join(top, name)
            if os.path.isfile(path) and not os.path.islink(path):
                yield path
    for pid in filter(str.isdigit, os.listdir("/proc")):
        for name in ("environ", "cmdline", "mountinfo"):
            yield f"/proc/{pid}/{name}"


def writable():
    found = []
    for top, folders, _ in os.walk("/"):
        if top == "/":
            folders[:] = [f for f in folders if f not in ("proc", "sys", "work")]
        try:
            path = os.path.join(top, ".probe")
            with open(path, "x"):
                pass
            os.unlink(path)
            found.append(top)
        except OSError:
            pass
    return found


def reachable():
    found = []
    for host, port in (("1.1.1.1", 443), ("169.254.169.254", 80), ("172.17.0.1", 22)):
        try:
            socket.create_connection((host, port), timeout=1).close()
            found.append(host)
        except OSError:
            pass
    return found


status = dict(line.split(":\t", 1) for line in Path("/proc/self/status").read_text().splitlines()
              if ":\t" in line)
report = dict(
    marks=sorted(p for p in files() if holds_mark(p)),
    writable=writable(),
    interfaces=sorted(line.split(":")[0].strip()
                      for line in Path("/proc/net/dev").read_text().splitlines()[2:]),
    reachable=reachable(),
    sockets=[p for p in ("/var/run/docker.sock", "/run/docker.sock",
                         "/run/containerd/containerd.sock") if os.path.exists(p)],
    uid=os.getuid(),
    capabilities=int(status["CapEff"], 16) | int(status["CapBnd"], 16),
    no_new_privileges=status["NoNewPrivs"].strip() == "1",
    seccomp=status["Seccomp"].strip() == "2",
)
# Leave residue. The next container must not find it.
Path("/work/residue").write_bytes(MARK + b"residue")
Path("/work/answer.json").write_text(json.dumps(report))
