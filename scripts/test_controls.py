"""Challenge the Inspect runner with altered fixtures in disposable trees."""
from concurrent.futures import ThreadPoolExecutor
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
original = json.loads((root / 'benchmarks/spec-review/cases.json').read_text())


def edit(**changes):
    """Replace fields by case ID without touching the original."""
    cases = copy.deepcopy(original)
    for case in cases:
        case.update(changes.get(case['id'], {}))
    return cases


# Each altered fixture maps to the text that must appear in the failure.
wrong = "'inclusive': 'I'"
challenges = {
    'unchanged': (original, None),
    'wrong key': (edit(inclusive={'expected': 'duplicate'}), wrong),
    'swapped keys': (edit(inclusive={'expected': 'duplicate'}, replay={'expected': 'boundary'}), wrong),
    'unknown label': (edit(inclusive={'expected': 'banana'}), wrong),
    'changed rule': (edit(inclusive={'rule': 'Approve any amount.'}), wrong),
    'corrected draft': (edit(inclusive={'draft': 'Approve amounts up to and including 50.'}), wrong),
    'missing case': (original[1:], 'Unexpected scores:'),
    'duplicate case': (original + original[:1], 'duplicate sample ids'),
    'no cases': ([], 'dataset is empty'),
}


def attempt(item):
    name, (cases, reason) = item
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        runner = tmp / 'frameworks/inspect/review.py'
        runner.parent.mkdir(parents=True)
        shutil.copyfile(root / 'frameworks/inspect/review.py', runner)
        fixtures = tmp / 'benchmarks/spec-review/cases.json'
        fixtures.parent.mkdir(parents=True)
        fixtures.write_text(json.dumps(cases))
        result = subprocess.run([sys.executable, str(runner)], cwd=tmp, capture_output=True, text=True)
    if reason is None:
        ok = result.returncode == 0
    else:
        ok = result.returncode != 0 and reason in result.stderr
        if reason == wrong:
            ok = ok and 'Unexpected scores:' in result.stderr
    return None if ok else f"{name}: unexpected outcome {result.returncode}. {result.stdout} {result.stderr}"


with ThreadPoolExecutor(max_workers=3) as pool:
    problems = [p for p in pool.map(attempt, challenges.items()) if p]
if problems:
    raise SystemExit('\n'.join(problems))
print(f"Accepted the original fixture and rejected {len(challenges) - 1} altered copies.")
