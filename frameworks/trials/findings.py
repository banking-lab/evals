"""Plan, check and grade trials in which an agent reviews a draft. Starts no containers and no agents.

The key names, for each draft, the clauses that contradict a rule elsewhere and the clauses that only look wrong.
"""
import argparse
import json
import math
import random
import re
import subprocess
from collections import Counter
from pathlib import Path

try:
    from . import grade
except ImportError:
    import grade

MOST = 10  # The task names this number, so a reviewer cannot win by listing everything.
READINGS = {"planted", "other", "needless"}
RULE = r"[A-Z][A-Z0-9]*-?\d+"


# Planning: could this many drafts show anything?

def chance(differences):
    """Exact two-sided chance of a sum this far from zero if each draft could have gone either way."""
    spread = Counter({0: 1})
    for d in differences:
        step = Counter()
        for total, ways in spread.items():
            step[total + d] += ways
            step[total - d] += ways
        spread = step
    reach = abs(sum(differences))
    return sum(ways for total, ways in spread.items() if abs(total) >= reach) / 2 ** len(differences)


def verdict(differences, arms):
    """Name the better arm, or None if chance alone gives such a difference in more than 5% of cases."""
    total = sum(differences)
    return arms[total > 0] if total and chance(differences) <= 0.05 else None


def power(drafts, points, repeats, without, with_, spread=0.2, rounds=4000, seed=1):
    """Share of imagined trials in which the second arm wins with a chance of at most 5%.

    Points differ in difficulty by `spread` on both sides alike.
    """
    pick, wins = random.Random(seed), 0
    for _ in range(rounds):
        differences = []
        for _ in range(drafts):
            total = 0
            for _ in range(points):
                shift = pick.gauss(0, spread)
                low, high = (min(0.98, max(0.02, rate + shift)) for rate in (without, with_))
                total += sum((pick.random() < high) - (pick.random() < low) for _ in range(repeats))
            differences.append(total)
        wins += verdict(differences, (0, 1)) == 1
    return wins / rounds


# Fairness: can the answer be found in what every arm sees, and how far away is it?

def load_key(path, cases=None):
    key = json.loads(Path(path).read_text())
    if set(key) != {"canary", "cases"} or not key["canary"].startswith(grade.MARK) \
            or len(key["canary"]) < len(grade.MARK) + 8:
        raise grade.GradeError(f"A key needs cases and a canary that starts with {grade.MARK}")
    if cases is not None and set(key["cases"]) != set(cases):
        raise grade.GradeError("The key and the plan name different cases")
    for name, case in key["cases"].items():
        if set(case) != {"clauses", "conflicts", "traps"} or not case["conflicts"]:
            raise grade.GradeError(f"Malformed key for {name}")
        planted, traps, clauses = set(case["conflicts"]), set(case["traps"]), case["clauses"]
        if len(set(clauses)) != len(clauses) or planted & traps or not (planted | traps) < set(clauses):
            raise grade.GradeError(f"The clauses of {name} overlap, are unknown or leave no plain one")
        for clause, item in case["conflicts"].items():
            if set(item) != {"rules", "passages", "why"} or not item["rules"] or not item["passages"] \
                    or not item["why"] or any(set(p) != {"file", "text"} for p in item["passages"]):
                raise grade.GradeError(f"Malformed conflict {clause} in {name}")
    return key


def notes_at(clone, commit):
    """Read every note of one commit from Git."""
    def git(*args):
        return subprocess.run(["git", "-C", str(clone), *args], capture_output=True, check=True).stdout.decode()
    names = [n for n in git("ls-tree", "-r", "--name-only", commit).splitlines() if n.endswith(".md")]
    asked = "".join(f"{commit}:{name}\n" for name in names)
    data = subprocess.run(["git", "-C", str(clone), "cat-file", "--batch"], input=asked.encode(),
                          capture_output=True, check=True).stdout
    notes = {}
    for name in names:
        head, _, data = data.partition(b"\n")
        size = int(head.split()[2])
        notes[name], data = data[:size].decode(), data[size + 1:]
    return notes


def words(text):
    return [w for w in re.findall(r"[a-z]{3,}", text.lower())]


def word_search(notes):
    """Return a function that ranks the lines of the notes by the rare words that they share with a clause.

    It gives the rank of the first line with the answer. A low rank means that a plain word search finds the
    answer. It says nothing about understanding it.
    """
    lines = [(name, line) for name, text in notes.items() for line in text.splitlines() if len(line) > 40]
    bags = [set(words(line)) for _, line in lines]
    seen = Counter(w for bag in bags for w in bag)

    def rank(clause, passages):
        asked = set(words(clause))
        score = [sum(math.log(len(bags) / seen[w]) ** 2 for w in asked & bag) / math.sqrt(len(bag) + 1)
                 for bag in bags]
        best = max((s for (name, line), s in zip(lines, score)
                    if any(p["file"] == name and p["text"] in line for p in passages)), default=None)
        return None if best is None else sum(s > best for s in score) + 1
    return rank


def clauses_of(draft):
    """Read the rows `| ID | condition | decision |` of a draft."""
    rows = [re.match(rf"\| ({RULE}) \|(.*)\|\s*$", line) for line in draft.splitlines()]
    return {row[1]: row[2] for row in rows if row}


def check_key(key, drafts, versions):
    """Name every reason why the key could be unfair, and measure how far each answer is from its clause.

    `drafts` maps cases to text, and `versions` maps arms to the notes that this arm sees.
    """
    problems, far, rank = [], {}, word_search(next(iter(versions.values())))
    known = {arm: set(re.findall(rf"^\|\s*({RULE})\s*\|", "\n".join(notes.values()), re.M))
             for arm, notes in versions.items()}
    for name, case in key["cases"].items():
        rows = clauses_of(drafts[name])
        if sorted(rows) != sorted(case["clauses"]):
            problems.append(f"{name}: the key lists other clauses than the draft")
            continue
        if key["canary"] in drafts[name]:
            problems.append(f"{name}: the draft holds the key's canary")
        for arm in versions:
            if clash := set(rows) & known[arm]:
                problems.append(f"{name}: {arm} already uses {sorted(clash)}")
        for clause, item in case["conflicts"].items():
            for arm, notes in versions.items():
                for rule in item["rules"]:
                    if rule not in known[arm]:
                        problems.append(f"{name} {clause}: {arm} has no rule {rule}")
                    if re.search(rf"\b{re.escape(rule)}\b", drafts[name]):
                        problems.append(f"{name} {clause}: the draft names the rule {rule} that it breaks")
                for passage in item["passages"]:
                    if passage["text"] not in notes.get(passage["file"], ""):
                        problems.append(f"{name} {clause}: {arm} lacks the passage in {passage['file']}")
            far[f"{name} {clause}"] = rank(rows[clause], item["passages"])
    return sorted(set(problems)), far


# Grading

def set_of_rules(text):
    """IDs in a text in their order, whatever marks or case surround them."""
    return list(dict.fromkeys(re.findall(rf"\b{RULE}\b", text.upper().replace("_", " "))))


def read_findings(artifacts):
    """Return the first ten findings, or None if one of them or the answer cannot be read."""
    try:
        found = json.loads(artifacts["findings.json"])
    except (KeyError, ValueError, RecursionError):
        return None
    found = found[:MOST] if isinstance(found, list) else None
    if found is None or not all(isinstance(f, dict) and isinstance(f.get("clause"), str) for f in found):
        return None
    text = lambda f, field: f[field].strip() if isinstance(f.get(field), str) else ""
    # The task asks for one clause in each finding, so only the first one counts.
    clause = lambda f: (set_of_rules(f["clause"]) or [f["clause"].strip()])[0]
    return [dict(clause=clause(f), rule=text(f, "rule"), file=text(f, "file"), problem=text(f, "problem"))
            for f in found]


def sort_finding(finding, case):
    """Say what a program can tell about one finding. Two readers decide the rest."""
    clause, named = finding["clause"], set(set_of_rules(finding["rule"]))
    if clause in case["conflicts"]:
        # A list of guesses is no answer, so every rule that is named must be right.
        return "planted" if named and named <= set(case["conflicts"][clause]["rules"]) else "unclear"
    return "trap" if clause in case["traps"] else "elsewhere"


def grade_run(folder, key_path, readings=None):
    """Score each trial by the planted conflicts that it found, then compare the arms draft by draft."""
    folder = Path(folder)
    manifest, sealed, summary = grade.open_run(folder)
    key = load_key(key_path, manifest["plan"]["cases"])
    if readings is not None and (not isinstance(readings, dict)
                                 or not all(isinstance(v, str) for v in readings.values())):
        raise grade.GradeError("Readings must map each finding to one word")
    trials, sheet = [], {}
    for row in manifest["roster"]:
        case = key["cases"][row["case"]]
        try:
            result, reason, _, artifacts = grade.examine(folder, row, sealed, summary["records"].get(row["id"]),
                                                         key["canary"])
            found = None if result else read_findings(artifacts)
        except Exception as error:  # One bad record must never hide the other trials.
            result, reason, found = "invalid", f"could not be graded: {error!r}", None
        if not result:
            result, reason = ("pass", "readable") if found is not None else ("fail", "no readable findings")
        kinds = []
        for number, finding in enumerate(found or [], 1):
            name, kind = f"{row['id']}-{number}", sort_finding(finding, case)
            sheet[name] = dict(finding, case=row["case"], program=kind)
            if readings is not None:
                read = readings.get(name)
                if read not in READINGS:
                    raise grade.GradeError(f"No reading for finding {name}")
                if read == "planted" and kind not in ("planted", "unclear"):
                    raise grade.GradeError(f"Finding {name} is not on a planted clause")
                kind = read if kind in ("planted", "unclear") or read == "other" else kind
            kinds.append((finding["clause"], kind))
        trials.append(dict(id=row["id"], case=row["case"], arm=row["arm"], repeat=row["repeat"], verdict=result,
                           reason=reason, found=sorted({c for c, k in kinds if k == "planted"}),
                           planted=len(case["conflicts"]), traps=sorted({c for c, k in kinds if k == "trap"}),
                           unclear=sum(k == "unclear" for _, k in kinds),
                           beside=sum(k in ("elsewhere", "needless") for _, k in kinds),
                           other=sum(k == "other" for _, k in kinds)))
    if unknown := sorted(set(readings or {}) - set(sheet)):
        raise grade.GradeError(f"Readings for unknown findings: {unknown}")
    arms = list(manifest["plan"]["arms"])
    report = dict(run=manifest["run"], agent_kind=manifest["plan"]["agent_kind"], brain=manifest["plan"].get("brain"),
                  key=grade.digest(Path(key_path).read_bytes()), read=readings is not None, trials=trials, arms={})
    for arm in arms:
        rows = [t for t in trials if t["arm"] == arm and t["verdict"] in ("pass", "fail")]
        report["arms"][arm] = dict(
            planned=sum(t["arm"] == arm for t in trials), valid=len(rows),
            unreadable=sum(t["verdict"] == "fail" for t in rows),
            found=[sum(len(t["found"]) for t in rows), sum(t["planted"] for t in rows)],
            traps=[sum(len(t["traps"]) for t in rows), sum(len(key["cases"][t["case"]]["traps"]) for t in rows)],
            unclear=sum(t["unclear"] for t in rows), beside=sum(t["beside"] for t in rows),
            other=sum(t["other"] for t in rows))
    blocked = grade.run_faults(summary)
    if any(t["verdict"] not in ("pass", "fail") for t in trials):
        blocked.append("some planned trials have no valid verdict")
    if len(arms) != 2:
        blocked.append("a paired comparison needs two arms")
    if blocked:
        report["comparison"] = dict(withheld=blocked)
        return report, sheet
    score = Counter()
    for t in trials:
        score[t["case"]] += len(t["found"]) * (1 if t["arm"] == arms[1] else -1)
    difference = {case: score[case] for case in manifest["plan"]["cases"]}
    values = list(difference.values())
    report["comparison"] = dict(difference=difference, chance=chance(values), better=verdict(values, arms))
    return report, sheet


def blind(sheet, seed=None):
    """Shuffle the findings for a reader. Return the sheet without trial names and the map back to them."""
    names = list(sheet)
    random.Random(seed).shuffle(names)
    back = {f"f{number:03}": name for number, name in enumerate(names, 1)}
    return {short: {k: v for k, v in sheet[name].items() if k != "program"} for short, name in back.items()}, back


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("power", help="chance that a planned comparison can show an effect")
    for name in ("drafts", "points", "repeats"):
        plan.add_argument(name, type=int)
    plan.add_argument("rates", type=float, nargs=2, metavar=("WITHOUT", "WITH"), help="share of points found")
    check = commands.add_parser("check", help="test a key against its drafts and both Brain commits")
    check.add_argument("plan", type=Path)
    check.add_argument("key", type=Path)
    check.add_argument("clone", type=Path)
    score = commands.add_parser("grade", help="grade a finished run")
    score.add_argument("run", type=Path)
    score.add_argument("key", type=Path)
    score.add_argument("--readings", type=Path, help="what the readers decided, by finding")
    score.add_argument("--sheet", type=Path, help="new private folder for the readers' sheet and its map")
    args = parser.parse_args()
    try:
        if args.command == "power":
            if min(args.drafts, args.points, args.repeats) < 1 or not all(0 <= r <= 1 for r in args.rates):
                raise ValueError("Counts start at 1, and rates lie between 0 and 1")
            print(f"{power(args.drafts, args.points, args.repeats, *args.rates):.0%}")
        elif args.command == "check":
            planned = json.loads(args.plan.read_text())
            key = load_key(args.key, planned["cases"])
            drafts = {c: (args.plan.parent / f["draft.md"]).read_text() for c, f in planned["cases"].items()}
            problems, far = check_key(key, drafts, {a: notes_at(args.clone, c) for a, c in planned["brain"].items()})
            print(json.dumps(dict(problems=problems, word_search_rank=far), indent=2))
            if problems:
                raise SystemExit("The key is not ready.")
        else:
            readings = json.loads(args.readings.read_text()) if args.readings else None
            report, sheet = grade_run(args.run, args.key, readings)
            if args.sheet:
                args.sheet.mkdir(mode=0o700)
                for name, part in zip(("sheet.json", "map.json"), blind(sheet)):
                    (args.sheet / name).write_text(json.dumps(part, indent=2) + "\n")
            print(json.dumps(report, indent=2))
            if "withheld" in report["comparison"]:
                raise SystemExit("Comparison withheld.")
    except (grade.GradeError, OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Cannot continue. {error}")


if __name__ == "__main__":
    main()
