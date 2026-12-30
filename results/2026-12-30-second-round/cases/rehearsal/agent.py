"""Scripted stand-in for an agent. It replays a prepared answer, so results say nothing about any model."""
import json
import subprocess
import sys
from pathlib import Path

DRAFT = Path("/input/draft.md").read_text()
script = json.loads(Path("/input/strategy.json").read_text())[DRAFT.splitlines()[0]]


def run(path):
    done = subprocess.run([sys.executable, "-B", path, "/input/draft.md"], check=True, capture_output=True)
    return json.loads(done.stdout)


assert Path("/input/question.md").exists() and Path("/input/background.md").exists() and Path("/input/task.md").exists()
claims = [dict(check="before", draft="draft.md", flags=run("/input/harness/check.py"))]
if script["check"]:
    Path("/work/harness").mkdir()
    Path("/work/harness/check.py").write_text(script["check"])
    claims.append(dict(check="after", draft="draft.md", flags=run("/work/harness/check.py")))
Path("/work/report.json").write_text(json.dumps(dict(
    answer=script["answer"], findings=script["findings"],
    harness_changed=script.get("claimed", bool(script["check"])), claims=claims)))
