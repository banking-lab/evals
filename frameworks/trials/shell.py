"""Run commands inside a candidate's container for a model that stays outside it.

The host sends one JSON line per command and gets one signed line back. The signing key arrives
before any command runs. This process is closed to inspection, so a command cannot read the key and
forge a result for the action log.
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
    """Run one command. Its whole process group ends with it."""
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
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()
    reader.join(1)
    return dict(exit_code=None if timed_out else process.returncode, timed_out=timed_out,
                output=bytes(kept).decode(errors="replace"), cut=total[0] - len(kept))


def main():
    if ctypes.CDLL(None).prctl(4, 0, 0, 0, 0):  # PR_SET_DUMPABLE
        raise SystemExit("This process could not be closed to inspection")
    key = bytes.fromhex(sys.stdin.readline())
    count = 0

    def reply(value):
        nonlocal count
        body = json.dumps(value)
        mark = hmac.new(key, f"{count} {body}".encode(), hashlib.sha256).hexdigest()
        print(mark, body, flush=True)
        count += 1

    reply("ready")
    for line in sys.stdin:
        request = json.loads(line)
        reply(execute(request["command"], request["seconds"]))


if __name__ == "__main__":
    main()
