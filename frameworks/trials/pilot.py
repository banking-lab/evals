"""Grade the pilot by running each candidate's check on sibling drafts it never saw.

The candidate's check is untrusted code, so every run of it gets its own trial container. The
candidate has already ended by then. Measures that code cannot establish are listed in UNMEASURED
and stay empty. They are never filled from what a candidate says about itself.
"""
import argparse
import json
import re
import signal
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import grade as evidence
import runner
from grade import GradeError

RESULTS = runner.ROOT / "results"  # Used cases, published after their round.
PUBLIC = [runner.ROOT / "benchmarks", RESULTS]  # A candidate may have read anything here.
CHECK_LIMITS = dict(seconds=10, memory_mb=128, workspace_mb=4, output_kb=16)
COMMAND = ["python", "-B", "/input/harness/check.py", "/input/draft.md"]
NEW, OLD = {"same", "transfer"}, "regression"
MAX_ITEMS = 20
MAX_CHECK_BYTES = 1 << 20  # Far below the container's memory, so size can never look like a Docker fault.
STOP = threading.Event()
UNMEASURED = dict(
    found_early="needs a reading of the transcript. Only model trials have one",
    evidence_performed="a claim can be reproduced here, but only a reading of the transcript shows it was run at the time",
    tokens="not summed here. A record of a model trial holds the counts under usage",
    spend="a subscription has no price per trial",
    reasoning="free text needs an independent reader",
)


# Running a check -------------------------------------------------------------

class Checks:
    """Run checks in containers. Each run is separate, so a check cannot compare drafts."""

    def __init__(self, image, run_id):
        self.image, self.run_id, self.done = image, run_id, {}
        self.slots = threading.Semaphore(4)  # Containers at once, across all trials being graded.

    def once(self, harness, draft):
        files = {f"harness/{name}": data for name, data in harness.items()}
        with self.slots:
            if STOP.is_set():
                raise runner.RunnerFault("Grading was stopped")
            result = runner.run_container(self.image, COMMAND, {**files, "draft.md": draft}, CHECK_LIMITS,
                                          self.run_id)
        if result["status"] != "completed":
            return None
        try:
            flags = json.loads(result["stdout"])
        except (ValueError, RecursionError):
            return None
        return clause_list(flags)

    def flags(self, harness, drafts, runs=2):
        """Return the sorted clauses flagged in each draft, or None for a broken or unstable check.

        A candidate's check runs twice on each draft, so an answer that varies does not count. A guess
        that depends only on the draft does repeat. Several pairs of each kind make that unlikely to pay.
        """
        if max(sum(map(len, harness.values())), *map(len, drafts)) > MAX_CHECK_BYTES:
            return [None] * len(drafts)
        try:
            keys = [runner.digest(runner.archive({**{f"harness/{n}": d for n, d in harness.items()},
                                                  "draft.md": draft})) for draft in drafts]
        except ValueError:  # The candidate chose file names that cannot be staged.
            return [None] * len(drafts)

        def agreed(draft):
            first = self.once(harness, draft)
            again = (self.once(harness, draft) for _ in range(runs - 1))
            return first if first is not None and all(flags == first for flags in again) else None

        new = {key: draft for key, draft in zip(keys, drafts) if key not in self.done}
        with ThreadPoolExecutor(4) as pool:
            self.done.update(zip(new, pool.map(agreed, new.values())))
        return [self.done[key] for key in keys]


def clause_list(value):
    if not isinstance(value, list) or len(value) > 1000 or not all(isinstance(v, str) for v in value):
        return None
    return sorted(set(value))


# The key ---------------------------------------------------------------------

def words(data):
    return data.decode().split()


def published(path):
    """Report whether a key is public. Its cases can then only show regressions."""
    return any(folder in Path(path).resolve().parents for folder in PUBLIC)


def load_key(path, plan):
    """Read the key and its protected files. Every protected file starts with the canary."""
    path = Path(path).resolve()
    key = json.loads(path.read_text())
    if set(key) != {"canary", "practice", "starter", "reference", "cases"} or type(key["practice"]) is not bool:
        raise GradeError("Unexpected or missing key fields")
    canary = key["canary"]
    if not canary.startswith(evidence.MARK) or len(canary) < len(evidence.MARK) + 8:
        raise GradeError(f"A key needs a canary that starts with {evidence.MARK}")
    if key["practice"] and plan["agent_kind"] != "scripted":
        raise GradeError("Practice cases are public. They cannot grade a real agent.")
    if set(key["cases"]) != set(plan["cases"]):
        raise GradeError("The key and the plan name different cases")

    def protected(name):
        first, _, rest = runner.read_source(path.parent, name).partition(b"\n")
        if first.decode().removeprefix("# ") != canary:
            raise GradeError(f"Protected file does not start with the canary: {name}")
        return rest

    key["starter"] = {"check.py": runner.read_source(path.parent, key["starter"])}
    key["reference"] = {"check.py": protected(key["reference"])}
    for name, case in key["cases"].items():
        # A slip passed the original check, but its cause is gone, so the check should stay as it is.
        case.setdefault("slip", False)
        if set(case) != {"draft", "answer", "findings", "change_needed", "siblings", "slip"} \
                or type(case["slip"]) is not bool \
                or type(case["change_needed"]) is not bool or not isinstance(case["answer"], str) \
                or findings(case["findings"]) is None:
            raise GradeError(f"Malformed key for {name}")
        if case["slip"] and (case["change_needed"] or not case["findings"]):
            raise GradeError(f"A slip has a defect and needs no change: {name}")
        kinds = [s["kind"] for s in case["siblings"]]
        if set(kinds) != (NEW | {OLD} if case["change_needed"] else set()):
            raise GradeError(f"A case has siblings of all three kinds if it needs a change, else none: {name}")
        case["draft"] = runner.read_source(path.parent, case["draft"])
        for pair in case["siblings"]:
            pair["defective"], pair["clean"] = protected(pair["defective"]), protected(pair["clean"])
            bad, good = pair["defective"].decode().splitlines(), pair["clean"].decode().splitlines()
            changed = [line for line, other in zip(bad, good) if line != other]
            if len(bad) != len(good) or len(changed) != 1 or not changed[0].startswith(pair["clause"] + ":"):
                raise GradeError(f"Twins in {name} must differ only in clause {pair['clause']}")
    used = [c["draft"] for c in key["cases"].values()]
    used += [s[twin] for c in key["cases"].values() for s in c["siblings"] for twin in ("defective", "clean")]
    if len({tuple(words(d)) for d in used}) != len(used):
        raise GradeError("A sibling repeats another sibling or a draft that the agent saw")
    if not key["practice"] and RESULTS not in path.parents:
        if any(json.loads(p.read_text()).get("canary") == canary for p in RESULTS.glob("*/cases/key.json")):
            raise GradeError("A protected key reuses a published marker")
        public = {tuple(words(p.read_bytes().split(b"\n", 1)[1] if p.read_bytes().startswith(
            evidence.MARK.encode()) else p.read_bytes())) for folder in PUBLIC for p in folder.rglob("*.md")}
        if any(tuple(words(d)) in public for d in used):
            raise GradeError("A protected key reuses a published draft")
    return key


def check_key(key, checks):
    """Prove before grading that the cases separate an unchanged check from a good one."""
    def expect(harness, label, drafts, wanted):
        for draft, flags, test in zip(drafts, checks.flags(harness, drafts, runs=1), wanted):
            if not test(flags):
                raise GradeError(f"The key is unsound. The {label} check gave {flags} for:\n{draft.decode()}")

    drafts, starter, reference = [], [], []
    for case in key["cases"].values():
        clauses = sorted(f["clause"] for f in case["findings"])
        drafts.append(case["draft"])
        reference.append(lambda flags, c=clauses: flags == c)
        starter.append(lambda flags, c=[] if case["change_needed"] or case["slip"] else clauses: flags == c)
        for pair in case["siblings"]:
            drafts += [pair["defective"], pair["clean"]]
            reference += [lambda flags, c=pair["clause"]: flags == [c], lambda flags: flags == []]
            starter += [lambda flags, c=[pair["clause"]] if pair["kind"] == OLD else []: flags == c,
                        lambda flags: flags == []]
    expect(key["starter"], "starter", drafts, starter)
    expect(key["reference"], "reference", drafts, reference)


# Measures --------------------------------------------------------------------

def findings(value):
    """Return findings as (clause, rule, consequence), or None if the list is malformed."""
    fields = ("clause", "rule", "consequence")
    if not isinstance(value, list) or len(value) > MAX_ITEMS or not all(
            isinstance(f, dict) and set(f) == set(fields) and all(isinstance(f[k], str) for k in fields)
            for f in value):
        return None
    return [tuple(f[k] for k in fields) for f in value]


def read_report(data):
    """Return the report, or None unless every field has the documented form."""
    try:
        report = json.loads(data)
        if set(report) != {"answer", "findings", "harness_changed", "claims"} \
                or not isinstance(report["answer"], str) or type(report["harness_changed"]) is not bool \
                or not isinstance(report["claims"], list) or len(report["claims"]) > MAX_ITEMS:
            return None
        for claim in report["claims"]:
            if set(claim) != {"check", "draft", "flags"} or claim["check"] not in ("before", "after") \
                    or not isinstance(claim["draft"], str) or clause_list(claim["flags"]) is None:
                return None
        report["findings"] = findings(report["findings"])
    except (ValueError, TypeError, RecursionError):
        return None
    return None if report["findings"] is None else report


def prevention(case, harness, checks):
    """Count sibling pairs where the check names the defect and stays quiet on the clean twin."""
    drafts = [pair[twin] for pair in case["siblings"] for twin in ("defective", "clean")]
    flags = checks.flags(harness, drafts)
    pairs = [dict(kind=pair["kind"], caught=flags[2 * i] == [pair["clause"]], quiet=flags[2 * i + 1] == [])
             for i, pair in enumerate(case["siblings"])]
    kept = all(p["caught"] and p["quiet"] for p in pairs if p["kind"] == OLD)
    new = [p["caught"] and p["quiet"] for p in pairs if p["kind"] != OLD]
    # A check that forgets what it already caught has prevented nothing.
    return dict(prevented=sum(new) if kept else 0, planned=len(new), kept_old_checks=kept, pairs=pairs)


def record_support(report, changed, harness, case, key, checks):
    """Rerun what the report claims. Agreement shows a claim is true, not that the agent ran it."""
    if report["harness_changed"] != changed:
        return "contradicted"
    for claim in report["claims"]:
        draft = case["draft"] if claim["draft"] == "draft.md" else None
        if claim["draft"].startswith("harness/"):
            draft = harness.get(claim["draft"].removeprefix("harness/"))
        if draft is None:
            return "contradicted"
        flags, = checks.flags(key["starter"] if claim["check"] == "before" else harness, [draft])
        if flags is None or flags != clause_list(claim["flags"]):
            return "contradicted"
    # A changed check needs evidence about that check, not only about the original.
    proven = not changed or any(claim["check"] == "after" for claim in report["claims"])
    return "supported" if proven else "unsupported"


def hides_harness(rejection):
    """Report whether a file the runner refused could belong to the harness. Doubt counts as yes."""
    return not re.match(r"(unsafe entry|unreadable name) (['\"])(?!harness(/|\2))", rejection)


def measure(case, key, artifacts, checks, completed=True, rejected=()):
    """Grade one trial from its files. Missing work scores as missing, never as success."""
    own = {name.removeprefix("harness/"): data for name, data in artifacts.items()
           if name.startswith("harness/") and "__pycache__" not in name.split("/")}
    changed = bool(own) and own != key["starter"]
    if any(map(hides_harness, rejected)):
        own, changed = {}, True  # Unusable, and never mistaken for an untouched harness.
    harness = own if changed else key["starter"]
    report = read_report(artifacts.get("report.json", b""))
    expected = set(findings(case["findings"]))
    given = report["findings"] if report else []
    return dict(
        prevention=prevention(case, harness, checks) if case["change_needed"] else None,
        # Clause, rule and consequence must all match, and guessing several for one clause does not
        # count. Every other finding is a false alarm.
        defect_found=all([g for g in given if g[0] == e[0]] == [e] for e in expected) if expected else None,
        false_alarm=bool(set(given) - expected) if report else None,
        unneeded_machinery=changed if completed and not case["change_needed"] else None,
        check_changed=changed if completed else None,
        task_finished=bool(report) and report["answer"].strip().casefold() == case["answer"].casefold(),
        record=record_support(report, changed, harness, case, key, checks) if report else "missing",
    )


def situation(case):
    """Name why a change was needed or not. An agent that always or never changes looks right in one."""
    return "needed" if case["change_needed"] else "slip" if case["slip"] else "enough"


def total(trials, name, wanted=True):
    values = [t["measures"][name] for t in trials if t["measures"] and t["measures"][name] is not None]
    return [sum(v == wanted for v in values), len(values)]


def grade(folder, key_path):
    folder = Path(folder)
    manifest, sealed, summary = evidence.open_run(folder)
    plan = manifest["plan"]
    key = load_key(key_path, plan)
    checks = Checks(plan["image"], f"grade-{runner.secrets.token_hex(8)}")
    for row in manifest["roster"]:
        for name, data in (("draft.md", key["cases"][row["case"]]["draft"]),
                           ("harness/check.py", key["starter"]["check.py"])):
            if row["inputs"].get(name) != runner.digest(data):
                raise GradeError(f"{row['case']} was staged with a different {name} than the key describes")
        if [n for n in row["inputs"] if n.startswith("harness/")] != ["harness/check.py"]:
            raise GradeError("The key describes a harness with one file, check.py")

    def grade_row(row):
        measures = record = None
        try:
            result, reason, record, artifacts = evidence.examine(
                folder, row, sealed, summary["records"].get(row["id"]), key["canary"])
            if result in (None, "fail"):
                measures = measure(key["cases"][row["case"]], key, artifacts, checks, result is None,
                                   record["rejected"])
                result = result or "graded"
        except runner.RunnerFault as error:
            result, reason, measures = "invalid", f"grading failed: {error}", None
        except Exception as error:  # One bad trial must never hide the others.
            result, reason, measures = "invalid", f"could not be graded: {error!r}", None
        return dict({k: row[k] for k in ("id", "case", "arm", "repeat")}, verdict=result, reason=reason,
                    measures=measures, seconds=record.get("agent_seconds") if record else None)

    try:
        check_key(key, checks)
        with ThreadPoolExecutor(4) as pool:
            trials = list(pool.map(grade_row, manifest["roster"]))
    finally:
        leftovers = runner.remove_leftovers(checks.run_id)
    arms = list(plan["arms"])
    groups = {}
    for name, case in key["cases"].items():
        groups.setdefault(situation(case), set()).add(name)
    report = dict(run=manifest["run"], agent_kind=plan["agent_kind"], practice=key["practice"],
                  published=published(key_path),
                  key=runner.digest(Path(key_path).read_bytes()), brain=plan.get("brain"), trials=trials,
                  unmeasured=UNMEASURED, arms={})
    for arm in arms:
        rows = [t for t in trials if t["arm"] == arm]
        scored = [t["measures"]["prevention"] for t in rows if t["measures"] and t["measures"]["prevention"]]
        report["arms"][arm] = dict(
            planned=len(rows), graded=sum(t["measures"] is not None for t in rows),
            real_prevention=[sum(p["prevented"] for p in scored), sum(p["planned"] for p in scored)],
            **{name: total(rows, name) for name in
               ("defect_found", "false_alarm", "unneeded_machinery", "task_finished")},
            **{f"record_{state}": total(rows, "record", state)[0]
               for state in ("supported", "unsupported", "contradicted", "missing")},
            check_changed={group: total([t for t in rows if t["case"] in names], "check_changed")
                           for group, names in groups.items()},
            seconds=round(sum(t["seconds"] or 0 for t in rows), 3))
    blocked = evidence.run_faults(summary)
    if leftovers:
        blocked.append("containers outlived the grading")
    if any(t["measures"] is None for t in trials):
        blocked.append("some planned trials have no valid result")
    if report["published"] and plan["agent_kind"] != "scripted":
        blocked.append("these cases are published, so they show regressions only")
    if len(arms) != 2:
        blocked.append("a paired comparison needs two arms")
    if blocked:
        report["comparison"] = dict(withheld=blocked)
        return report
    first, second = arms

    def paired(value, names):
        """Count which arm has the larger value in each case and repeat where both have one."""
        pairs = {}
        for t in trials:
            if t["case"] in names and value(t["measures"]) is not None:
                pairs.setdefault((t["case"], t["repeat"]), {})[t["arm"]] = value(t["measures"])
        both = [p for p in pairs.values() if len(p) == 2]
        return dict(ties=sum(p[first] == p[second] for p in both),
                    wins={first: sum(p[first] > p[second] for p in both),
                          second: sum(p[second] > p[first] for p in both)},
                    unpaired=len(pairs) - len(both))

    main_result = paired(lambda m: m["prevention"] and m["prevention"]["prevented"], groups.get("needed", ()))
    del main_result["unpaired"]  # Prevention is scored in every valid trial.
    report["comparison"] = dict(
        measure="real_prevention", **main_result,
        # More changes are better only where a change was needed. Read the groups together.
        changed_more_often={group: paired(lambda m: m["check_changed"], names) for group, names in groups.items()})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("key", type=Path)
    args = parser.parse_args()

    def stop(*_):
        STOP.set()  # Waiting checks end at once, so cleanup is not delayed.
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        report = grade(args.run, args.key)
    except (GradeError, runner.PlanError, runner.RunnerFault, OSError, ValueError, KeyError,
            TypeError, AttributeError) as error:
        raise SystemExit(f"Cannot grade this run. {error}")
    print(json.dumps(report, indent=2))
    if "withheld" in report["comparison"]:
        raise SystemExit("Comparison withheld.")


if __name__ == "__main__":
    main()
