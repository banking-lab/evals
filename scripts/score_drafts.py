"""Replay a trusted, pinned, dependency-free draft checker on labelled public text.

Every text is checked against every prompt. A prompt the checker does not contain is
reported as absent, never as a missed cue. Labels state what should happen. The
baseline records what each pinned checker did, including its known faults.
"""
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

KINDS = ("cue", "control", "paraphrase", "unrelated")
BENCH = Path(__file__).resolve().parents[1] / "benchmarks/draft-review"


def validate(fixture):
    prompts, cases = fixture["prompts"], fixture["cases"]
    if not prompts or not all(p["marker"] and p["source"] for p in prompts.values()):
        raise ValueError("Every prompt needs a marker and a source literal")
    ids, texts = set(), set()
    for case in cases:
        key, expect, allow = case["id"], set(case["expect"]), set(case["allow"])
        text = case["text"].strip()
        if not key or key in ids or not text or "\n" in text or text.lower() in texts:
            raise ValueError(f"Duplicate or empty case {key}")
        if case["kind"] not in KINDS or (expect | allow) - prompts.keys() or expect & allow:
            raise ValueError(f"Invalid labels for {key}")
        if bool(expect) != (case["kind"] in ("cue", "paraphrase")):
            raise ValueError(f"Kind and expected prompts disagree for {key}")
        ids.add(key)
        texts.add(text.lower())
    for name in prompts:
        if not any(name in case["expect"] for case in cases):
            raise ValueError(f"No case expects {name}")
    if not any(not case["expect"] for case in cases):
        raise ValueError("No case expects silence")


def score(review, source, fixture, draft):
    """Return absent prompts plus the case:prompt pairs that hit, missed or misfired."""
    prompts = fixture["prompts"]
    result = {"absent": sorted(n for n, p in prompts.items() if p["source"] not in source),
              "hits": [], "misses": [], "alarms": []}

    def fired(text):
        draft.write_text(text + "\n", encoding="utf-8")
        with redirect_stdout(StringIO()) as output:
            review(draft)
        return {n for n, p in prompts.items() if p["marker"] in output.getvalue()}

    for case in fixture["cases"]:
        seen = fired(case["text"])
        if seen & set(result["absent"]):
            raise ValueError(f"Prompt fired but its source literal is absent in {case['id']}")
        for name in prompts:
            pair = f"{case['id']}:{name}"
            if name in case["expect"]:
                if name not in result["absent"]:
                    result["hits" if name in seen else "misses"].append(pair)
            elif name in seen and name not in case["allow"]:
                result["alarms"].append(pair)
    return result


def report(revision, result, fixture):
    print(revision, "absent prompts:", ", ".join(result["absent"]) or "none")
    kind = {c["id"]: c["kind"] for c in fixture["cases"]}
    for name in KINDS:
        def pick(field):
            return [p for p in result[field] if kind[p.split(":")[0]] == name]
        hits, misses, alarms = pick("hits"), pick("misses"), pick("alarms")
        total = len(hits) + len(misses)
        texts = sum(k == name for k in kind.values())
        noisy = len({p.split(":")[0] for p in alarms})
        found = f"detected {len(hits)}/{total}" if total else "nothing to detect"
        print(f"  {name}: {found}, texts with false alarms {noisy}/{texts}")
        for label, pairs in (("missed", misses), ("false alarm", alarms)):
            if pairs:
                print(f"    {label}:", ", ".join(pairs))


def differences(result, baseline):
    changes = []
    for field in ("absent", "misses", "alarms"):
        now, before = set(result[field]), set(baseline[field])
        changes += [f"new in {field}: {x}" for x in sorted(now - before)]
        changes += [f"gone from {field}: {x}" for x in sorted(before - now)]
    return changes


def main(source, revision, bench=BENCH):
    script = Path(source)
    fixture = json.loads((bench / "cases.json").read_text(encoding="utf-8"))
    baseline = json.loads((bench / "baselines.json").read_text(encoding="utf-8")).get(revision)
    if baseline is None:
        raise ValueError(f"No baseline for {revision}")
    content = script.read_bytes()
    if hashlib.sha256(content).hexdigest() != baseline["sha256"]:
        raise ValueError("Unexpected checker contents")
    validate(fixture)
    review = runpy.run_path(source)["draft_questions"]
    with TemporaryDirectory() as folder:
        result = score(review, content.decode(), fixture, Path(folder) / "Draft.md")
    report(revision, result, fixture)
    changes = differences(result, baseline)
    if changes:
        raise ValueError("Unexpected prompt coverage. Review each change.\n" + "\n".join(changes))


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except ValueError as error:
        raise SystemExit(str(error))
