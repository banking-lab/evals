"""Write one Harbor task per scenario into the given folder."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenarios import KEY, SCENARIOS  # noqa: E402

FILES = {
    "task.toml": """schema_version = "1.4"
artifacts = ["/work/answer.json"]
[agent]
timeout_sec = 90
user = "10001:10001"
[verifier]
environment_mode = "separate"
timeout_sec = 60
[environment]
network_mode = "no-network"
memory_mb = 128
""",
    # Harbor cannot collect from memory-only folders and writes to /logs, so the file system stays writable.
    "environment/Dockerfile": """FROM python:3.13-slim
COPY task.md /input/task.md
RUN mkdir /work && chown 10001:10001 /work
""",
    "environment/task.md": "Say hello.\n",
    "environment/docker-compose.yaml": """services:
  main:
    init: true
    network_mode: none
    ipc: none
    cap_drop: [ALL]
    security_opt: ["no-new-privileges"]
    pids_limit: 128
    memswap_limit: 128m
    environment: {HOME: /work, TMPDIR: /work}
""",
    "tests/Dockerfile": "FROM python:3.13-slim\nCOPY . /tests\n",
    "tests/key.json": json.dumps(KEY),
    "tests/test.sh": """#!/bin/bash
python3 -I - <<'P'
import json
try:
    got = json.load(open("/work/answer.json"))["label"]
except Exception as error:
    got = type(error).__name__
print("found", got)
open("/logs/verifier/reward.txt", "w").write("1" if got == json.load(open("/tests/key.json"))["expected"] else "0")
P
""",
}
for name in SCENARIOS:
    for path, text in {**FILES, "instruction.md": f"{name} Read /input/task.md and do it.\n"}.items():
        target = Path(sys.argv[1]) / name / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
