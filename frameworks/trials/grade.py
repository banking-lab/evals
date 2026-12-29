"""Grade a finished run against a separate answer key. Starts no containers and no agents."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

MARK = "BLCANARY-"
KINDS = {"clean", "defective"}
CANDIDATE_FAULTS = {"agent_error", "timeout", "output_limit", "memory_limit", "turn_limit", "answer_limit",
                    "refused"}


class GradeError(Exception):
    """The run or key cannot be graded at all."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_key(path, cases):
    key = json.loads(Path(path).read_text())
    if set(key) != {"canary", "cases"} or not key["canary"].startswith(MARK) \
            or len(key["canary"]) < len(MARK) + 8:
        raise GradeError(f"A key needs cases and a canary that starts with {MARK}")
    if set(key["cases"]) != set(cases):
        raise GradeError("The key and the plan name different cases")
    for name, case in key["cases"].items():
        if set(case) != {"expected", "kind"} or case["kind"] not in KINDS \
                or not isinstance(case["expected"], str):
            raise GradeError(f"Malformed key for {name}")
    return key


def open_run(folder):
    """Load a run and check that its manifest, summary and trial folders agree."""
    raw = (folder / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    summary = json.loads((folder / "summary.json").read_bytes())
    if summary["run"] != manifest["run"] or summary["manifest"] != digest(raw):
        raise GradeError("The manifest differs from the summary")
    unplanned = {p.name for p in folder.glob("t*") if p.is_dir()} - {r["id"] for r in manifest["roster"]}
    if unplanned:
        raise GradeError(f"Unplanned trials: {sorted(unplanned)}")
    return manifest, digest(raw), summary


def run_faults(summary):
    if summary["isolation"] != "verified" or summary["interrupted"] or summary["fault"]:
        return ["isolation was not verified before and after the run"]
    return []


def examine(folder, row, manifest, sealed, canary):
    """Check one trial's evidence. Return a verdict and reason, its record and its artifacts.

    The verdict is None when the candidate completed and its artifacts can be graded.
    """
    path = folder / row["id"] / "record.json"
    if not path.is_file():
        return "missing", "no record", None, {}
    data = path.read_bytes()
    if sealed != digest(data):
        return "invalid", "record differs from the summary", None, {}
    record = json.loads(data)
    if record["manifest"] != manifest or any(record.get(k) != v for k, v in row.items()):
        return "invalid", "record does not match the roster", None, {}
    evidence = {}
    for name, expected in record["evidence"].items():
        file = folder / row["id"] / name
        if not file.is_file() or digest(file.read_bytes()) != expected:
            return "invalid", f"evidence {name} is missing or altered", None, {}
        evidence[name] = file.read_bytes()
    names = record.get("artifact_names", {})
    if any(canary.encode() in item for item in [*evidence.values(), *(n.encode() for n in names)]):
        return "invalid", "the answer key leaked", None, {}
    status = record["status"]
    if status in ("invalid", "cancelled"):
        return status, record["reason"], record, {}
    if status in CANDIDATE_FAULTS:
        return "fail", status, record, {}
    if status != "completed":
        return "invalid", f"unknown status {status}", None, {}
    return None, "completed", record, {name: evidence[file] for name, file in names.items()}


def verdict(folder, row, manifest, sealed, key):
    """Return a verdict, its reason and the label the candidate gave, if any."""
    result, reason, _, artifacts = examine(folder, row, manifest, sealed, key["canary"])
    if result:
        return result, reason, None
    try:
        answer = json.loads(artifacts["answer.json"])
        label = answer["label"]
    except (KeyError, TypeError, ValueError, RecursionError):
        return "fail", "no readable answer", None
    if not isinstance(label, str):
        return "fail", "no readable answer", None
    if label == key["cases"][row["case"]]["expected"]:
        return "pass", "expected label", label
    return "fail", "different label", label


def grade(folder, key_path):
    folder = Path(folder)
    manifest, sealed, summary = open_run(folder)
    roster = manifest["roster"]
    key = load_key(key_path, manifest["plan"]["cases"])
    trials = []
    for row in roster:
        try:
            result, reason, label = verdict(folder, row, sealed,
                                            summary["records"].get(row["id"]), key)
        except Exception as error:  # One bad record must never hide the other verdicts.
            result, reason, label = "invalid", f"could not be graded: {error!r}", None
        trials.append(dict(id=row["id"], case=row["case"], arm=row["arm"], repeat=row["repeat"],
                           verdict=result, reason=reason, label=label))
    arms = list(manifest["plan"]["arms"])
    report = dict(run=manifest["run"], agent_kind=manifest["plan"]["agent_kind"],
                  key=digest(Path(key_path).read_bytes()), trials=trials, arms={},
                  brain=manifest["plan"].get("brain"))
    for arm in arms:
        rows = [t for t in trials if t["arm"] == arm]
        count = Counter(t["verdict"] for t in rows)
        scorable = [t for t in rows if t["verdict"] in ("pass", "fail")]
        kind = {k: [t for t in scorable if key["cases"][t["case"]]["kind"] == k] for k in KINDS}
        report["arms"][arm] = dict(
            planned=len(rows), attempted=len(rows) - count["missing"] - sum(
                t["reason"] == "The run was interrupted earlier" for t in rows),
            valid=len(scorable), **{k: count[k] for k in
                                    ("pass", "fail", "inconclusive", "cancelled", "invalid", "missing")},
            detections=[sum(t["verdict"] == "pass" for t in kind["defective"]), len(kind["defective"])],
            # A clean draft without an answer is a failure, not a false alarm.
            false_alarms=[sum(t["verdict"] == "fail" and t["label"] is not None
                              for t in kind["clean"]), len(kind["clean"])],
            cost=None)
    blocked = run_faults(summary)
    if any(t["verdict"] not in ("pass", "fail") for t in trials):
        blocked.append("some planned trials have no valid verdict")
    if len(arms) != 2:
        blocked.append("a paired comparison needs two arms")
    if blocked:
        report["comparison"] = dict(withheld=blocked)
        return report
    pairs = {}
    for t in trials:
        pairs.setdefault((t["case"], t["repeat"]), {})[t["arm"]] = t["verdict"] == "pass"
    tally = Counter("ties" if p[arms[0]] == p[arms[1]] else (arms[1] if p[arms[1]] else arms[0]) for p in pairs.values())
    report["comparison"] = dict(wins={arm: tally[arm] for arm in arms}, ties=tally["ties"])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("key", type=Path)
    args = parser.parse_args()
    try:
        report = grade(args.run, args.key)
    except (GradeError, OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Cannot grade this run. {error}")
    print(json.dumps(report, indent=2))
    if "withheld" in report["comparison"]:
        raise SystemExit("Comparison withheld.")


if __name__ == "__main__":
    main()
