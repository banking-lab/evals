"""Replay a trusted, pinned, dependency-free draft checker on labelled public text.

Every text is checked against every prompt. A prompt the checker does not contain is
reported as absent, never as a missed cue. A detection means the checker pointed at
the text. A question it asks about every draft is counted separately and earns no
detections. Labels state what should happen. Baselines record what each pinned checker
did, including its known faults.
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
# A draft with no banking content. Whatever prints here does not depend on the text.
NEUTRAL = "Hello."
FIELDS = ("absent", "always_asked", "hits", "misses", "alarms")
BENCH = Path(__file__).resolve().parents[1] / "benchmarks/draft-review"


def validate(fixture):
    prompts, cases = fixture["prompts"], fixture["cases"]
    if not prompts or not all(
            p["source"] and p["asked"] and p["lead"] and all(p["asked"] + p["lead"])
            for p in prompts.values()):
        raise ValueError("Every prompt needs source, asked and lead literals")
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
    """Return prompt availability and the case:prompt pairs that hit, missed or misfired."""
    prompts = fixture["prompts"]
    result = {"absent": sorted(n for n, p in prompts.items() if p["source"] not in source),
              "always_asked": [], "hits": [], "misses": [], "alarms": []}

    def run(text):
        draft.write_text(text + "\n", encoding="utf-8")
        with redirect_stdout(StringIO()) as output:
            review(draft)
        return "\n" + output.getvalue()

    def found(kind, output):
        return {n for n, p in prompts.items() if any(m in output for m in p[kind])}

    neutral = run(NEUTRAL)
    result["neutral_words"] = len(neutral.split())
    result["always_asked"] = sorted(found("asked", neutral))
    if found("lead", neutral):
        raise ValueError(f"Prompt points at a neutral draft: {sorted(found('lead', neutral))}")

    for case in fixture["cases"]:
        output = run(case["text"])
        seen = found("lead", output)
        if (seen | found("asked", output)) & set(result["absent"]):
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
    print(revision)
    print("  absent prompts:", ", ".join(result["absent"]) or "none")
    print("  asked about every draft:", ", ".join(result["always_asked"]) or "none")
    print("  words printed for a neutral draft:", result["neutral_words"])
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
    for field in FIELDS:
        now, before = set(result[field]), set(baseline[field])
        changes += [f"new in {field}: {x}" for x in sorted(now - before)]
        changes += [f"gone from {field}: {x}" for x in sorted(before - now)]
    if result["neutral_words"] != baseline["neutral_words"]:
        changes.append(f"neutral_words: {baseline['neutral_words']} to {result['neutral_words']}")
    return changes


def main(source, revision, bench=BENCH):
    script = Path(source)
    cases = (bench / "cases.json").read_bytes()
    record = json.loads((bench / "baselines.json").read_text(encoding="utf-8"))
    if hashlib.sha256(cases).hexdigest() != record["cases_sha256"]:
        raise ValueError("Cases changed. Review labels and results, then update the baselines.")
    fixture = json.loads(cases)
    baseline = record["checkers"].get(revision)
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
