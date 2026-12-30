"""Print one line per finished Harbor trial."""
import json
import sys
from pathlib import Path

for folder in sorted(Path(sys.argv[1]).glob("*__*")):
    result, talk = json.loads((folder / "result.json").read_text()), folder / "agent/talk.json"
    error, out = result["exception_info"], folder / "verifier/test-stdout.txt"
    print(f"{folder.name.split('__')[0]:16} score={result['verifier_result'] and result['verifier_result']['rewards']} "
          f"exception={error and error['exception_type']} agent={talk.exists() and json.loads(talk.read_text())['status']} "
          f"{out.read_text().strip() if out.exists() else '-'}")
