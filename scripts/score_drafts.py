"""Replay a trusted, pinned, dependency-free draft checker on public pairs."""
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import runpy
import sys

source, revision, digest, baseline = sys.argv[1:]
script = Path(source)
if hashlib.sha256(script.read_bytes()).hexdigest() != digest:
    raise SystemExit("Unexpected checker contents")
review = runpy.run_path(source)["draft_questions"]
cases = json.loads((Path(__file__).resolve().parents[1] / "benchmarks/draft-review/cases.json").read_text())
draft = script.with_name("Draft.md")


def fires(text, marker):
    draft.write_text(text + "\n", encoding="utf-8")
    with redirect_stdout(StringIO()) as output:
        review(draft)
    return marker in output.getvalue()


hits, alarms, seen = set(), set(), set()
for key, marker, cue, control in cases:
    if key in seen or cue == control or not marker:
        raise SystemExit(f"Invalid pair {key}")
    seen.add(key)
    if fires(cue, marker):
        hits.add(key)
    if fires(control, marker):
        alarms.add(key)
print(revision, f"hits {len(hits)}/{len(cases)}", "misses", sorted(seen - hits),
      "false alarms", sorted(alarms))
if not seen or hits != set(filter(None, baseline.split(","))) or alarms:
    raise SystemExit("Unexpected prompt coverage. Review the per-case changes.")
