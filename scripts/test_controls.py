"""Challenge the Inspect runner in a disposable tree with a wrong answer key."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as folder:
    tmp = Path(folder)
    runner = tmp / 'frameworks/inspect/review.py'
    runner.parent.mkdir(parents=True)
    shutil.copyfile(root / 'frameworks/inspect/review.py', runner)
    fixtures = tmp / 'benchmarks/spec-review/cases.json'
    fixtures.parent.mkdir(parents=True)
    cases = json.loads((root / 'benchmarks/spec-review/cases.json').read_text())
    next(case for case in cases if case['id'] == 'inclusive')['expected'] = 'duplicate'
    fixtures.write_text(json.dumps(cases))
    result = subprocess.run([sys.executable, str(runner)], cwd=tmp, capture_output=True, text=True)
    if result.returncode == 0 or 'Unexpected scores:' not in result.stderr or "'inclusive': 'I'" not in result.stderr:
        raise SystemExit(f"Wrong key did not trigger the intended failure. {result.stdout} {result.stderr}")
    print("Rejected the altered inclusive answer key in a disposable copy.")
