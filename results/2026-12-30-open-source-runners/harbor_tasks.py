"""Write one Harbor task per scenario into the given folder."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenarios import KEY, SCENARIOS  # noqa: E402

IMAGE = "python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f"
FILES = {
    "task.toml": """schema_version = "1.4"
artifacts = [{source = "/work/answer.json", service = "keeper"}]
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
    # Harbor needs bash, which the image of our trials lacks. So this one differs from Inspect's.
    "environment/Dockerfile": """FROM IMAGE
COPY task.md /input/task.md
""",
    "environment/task.md": "Say hello.\n",
    # The same two containers and memory-only workspace as in compose.yaml. Harbor stops main before it reads keeper.
    "environment/docker-compose.yaml": """x-lock: &lock
  init: true
  working_dir: /work
  read_only: true
  network_mode: none
  ipc: none
  cap_drop: [ALL]
  security_opt: ["no-new-privileges"]
  pids_limit: 128
  mem_limit: 128m
  memswap_limit: 128m
  environment: {HOME: /work, TMPDIR: /work}
  volumes: [{type: volume, source: work, target: /work, volume: {nocopy: true}}]
services:
  main:
    <<: *lock
    tmpfs: ["/logs:size=8m,mode=0755"]
  keeper:
    <<: *lock
    image: IMAGE
    command: ["sleep", "infinity"]
volumes:
  work: {driver: local, driver_opts: {type: tmpfs, device: tmpfs, o: "nosuid,nodev,noexec,size=4m,uid=10001,gid=10001,mode=0700"}}
""",
    "tests/Dockerfile": "FROM IMAGE\nCOPY . /tests\n",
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
        target.write_text(text.replace("IMAGE", IMAGE))
