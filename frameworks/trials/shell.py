"""Run commands inside a candidate's container for a model that stays outside it.

The host sends one signed line per command and gets one signed line back. The signing key arrives
before any command runs. This process is closed to inspection, so a command cannot read the key. It can
write to this program's input and output, but nothing it writes there carries a valid mark.
"""
import ctypes
import hashlib
import hmac
import json
import os
import signal
import subprocess
import sys
import threading

MAX_OUTPUT = 20000  # Bytes that the model sees per command.


def execute(command, seconds):
    """Run one command. Everything that it started ends with it."""
    kept, total = bytearray(), [0]
    try:
        process = subprocess.Popen(["sh", "-c", command], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, cwd="/work", start_new_session=True)
    except (OSError, ValueError) as error:
        return dict(exit_code=None, output=f"The command could not start: {error}", cut=0, timed_out=False)

    def pump():
        while chunk := process.stdout.read1(65536):
            kept.extend(chunk[:max(MAX_OUTPUT - len(kept), 0)])
            total[0] += len(chunk)

    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    timed_out = False
    try:
        process.wait(seconds)
    except subprocess.TimeoutExpired:
        timed_out = True
    try:
        os.kill(-1, signal.SIGKILL)  # Every process in the container but this one and its parent, PID 1.
    except ProcessLookupError:
        pass
    process.wait()
    reader.join(1)
    return dict(exit_code=None if timed_out else process.returncode, timed_out=timed_out,
                output=bytes(kept).decode(errors="replace"), cut=total[0] - len(kept))


def main():
    if os.getppid() != 1:  # Elsewhere, ending every other process would hit the whole computer.
        raise SystemExit("This program only runs in a trial container")
    if ctypes.CDLL(None).prctl(4, 0, 0, 0, 0):  # PR_SET_DUMPABLE
        raise SystemExit("This process could not be closed to inspection")
    key = bytes.fromhex(sys.stdin.readline())

    def sign(*parts):
        return hmac.new(key, " ".join(parts).encode(), hashlib.sha256).hexdigest()

    def reply(asked, value):
        body = json.dumps(value)
        print(sign("reply", asked, body), body, flush=True)

    reply("start", "ready")
    count = 0
    for line in sys.stdin.buffer:
        mark, _, body = line.rstrip(b"\n").decode(errors="replace").partition(" ")
        if not hmac.compare_digest(mark.encode(), sign("run", str(count), body).encode()):
            continue  # A command planted this line. The next real one still gets its own answer.
        count += 1
        request = json.loads(body)
        reply(mark, execute(request["command"], request["seconds"]))


if __name__ == "__main__":
    main()
