"""Run one command of a model inside its container and end everything that it started.

The trial runner on Inspect AI starts this program for every command. It takes the command from standard
input and prints the result. It is closed to inspection, so the command cannot reach its output.
"""
import ctypes
import json
import os
import runpy
import sys

if os.getppid() != 0:  # Docker starts it from outside. Elsewhere, ending every process would hit the whole computer.
    raise SystemExit("This program only runs in a trial container")
if ctypes.CDLL(None).prctl(4, 0, 0, 0, 0):  # PR_SET_DUMPABLE
    raise SystemExit("This process could not be closed to inspection")
request = json.load(sys.stdin)
print(json.dumps(runpy.run_path("/input/shell.py")["execute"](request["command"], request["seconds"])))
