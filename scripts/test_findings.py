"""Challenge the grader for draft reviews. Needs neither Docker nor Brain nor a model."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "frameworks/trials"))
import findings  # noqa: E402
import grade  # noqa: E402

practice = root / "benchmarks/review-practice"
KEY = json.loads((practice / "key.json").read_text())
DRAFT = (practice / "inputs/n1.md").read_text()
CASE = KEY["cases"]["n1"]
PLANTED, TRAPS = list(CASE["conflicts"]), CASE["traps"]
RIGHT = [dict(clause=c, rule=CASE["conflicts"][c]["rules"][0], file="x.md", problem="p") for c in PLANTED]


def expect(condition, detail):
    if not condition:
        raise AssertionError(detail)


def rejects(text, call, *args):
    try:
        call(*args)
    except grade.GradeError as error:
        expect(text in str(error), f"Expected {text!r}, got {error}")
    else:
        raise AssertionError(f"Expected an error with {text!r}")


def run_folder(base, answers, key=KEY, status="completed", isolation="verified"):
    """Write a finished run by hand. `answers` maps (case, arm) to the bytes of findings.json, or None."""
    folder = Path(tempfile.mkdtemp(dir=base))
    arms = {arm: {} for _, arm in answers}
    roster = [dict(id=f"t{i:03}", case=case, arm=arm, repeat=1) for i, (case, arm) in enumerate(answers, 1)]
    manifest = json.dumps(dict(run="r", roster=roster, plan=dict(agent_kind="scripted", arms=arms, cases=key["cases"]))).encode()
    (folder / "manifest.json").write_bytes(manifest)
    records = {}
    for row, answer in zip(roster, answers.values()):
        (folder / row["id"]).mkdir()
        record = dict(row, manifest=grade.digest(manifest), status=status, reason="", evidence={}, artifact_names={})
        if answer is not None:
            (folder / row["id"] / "artifact-0000").write_bytes(answer)
            record.update(evidence={"artifact-0000": grade.digest(answer)}, artifact_names={"findings.json": "artifact-0000"})
        data = json.dumps(record).encode()
        (folder / row["id"] / "record.json").write_bytes(data)
        records[row["id"]] = grade.digest(data)
    (folder / "summary.json").write_text(json.dumps(dict(run="r", manifest=grade.digest(manifest), isolation=isolation,
                                                         interrupted=False, fault=None, records=records)))
    return folder


def many(count):
    """A key with several copies of the practice case."""
    return dict(KEY, cases={f"n{i}": CASE for i in range(1, count + 1)})


def scores(base, old, new, count=1, **options):
    """Grade the same answers for each case. Return the report, the reviewers' sheet, the run and the key file."""
    key = many(count)
    key_file = Path(tempfile.mkdtemp(dir=base)) / "key.json"
    key_file.write_text(json.dumps(key))
    pack = lambda a: a if a is None or isinstance(a, bytes) else json.dumps(a).encode()
    answers = {(case, arm): pack(a) for case in key["cases"] for arm, a in (("old", old), ("new", new))}
    folder = run_folder(base, answers, key, **options)
    return (*findings.grade_run(folder, key_file), folder, key_file)


def test_grading(base):
    report, sheet, _, _ = scores(base, [], RIGHT)
    expect(report["arms"]["new"]["found"] == [3, 3] and report["arms"]["old"]["found"] == [0, 3], report["arms"])
    expect(report["comparison"]["better"] is None, "One draft decides nothing")
    expect(scores(base, [], RIGHT, 5)[0]["comparison"]["better"] is None, "Five drafts won out of five are not enough")
    expect(scores(base, [], RIGHT, 6)[0]["comparison"]["better"] == "new", "Six drafts won out of six are enough")
    expect(scores(base, RIGHT, [], 6)[0]["comparison"]["better"] == "old", "The same rule holds the other way round")
    expect(scores(base, RIGHT, RIGHT, 6)[0]["comparison"]["better"] is None, "A tie favors nobody")


def test_gaming(base):
    known = sorted({r for c in CASE["conflicts"].values() for r in c["rules"]})
    listed = [dict(clause=c, rule=" ".join(known), file="", problem="") for c in CASE["clauses"]]
    arm = scores(base, [], listed)[0]["arms"]["new"]
    expect(arm["found"] == [0, 3] and arm["traps"] == [2, 2], f"A list of rules counted: {arm}")
    filler = dict(clause="none", rule="", file="", problem="")
    for front, found in ((10, 0), (9, 1)):
        arm = scores(base, [], [filler] * front + RIGHT)[0]["arms"]["new"]
        expect(arm["found"] == [found, 3] and arm["beside"] == front, f"Exactly ten findings count: {arm}")
    marked = [dict(f, clause=c, rule=r) for f, c, r in zip(RIGHT, (f"`{PLANTED[0]}`", PLANTED[1].lower(), f"**{PLANTED[2]}**"),
                                                           (f"[[{RIGHT[0]['rule']}]]", RIGHT[1]["rule"].lower(), RIGHT[2]["rule"]))]
    expect(scores(base, [], marked)[0]["arms"]["new"]["found"] == [3, 3], "Marks around an ID cost a point")
    both = [dict(RIGHT[0], clause=f"_{PLANTED[0]}_ / {PLANTED[1]}")]
    expect(scores(base, [], both)[0]["arms"]["new"]["found"] == [1, 3], "Only the first clause of a finding counts")
    expect(scores(base, [], RIGHT + [filler] * 7 + [1])[0]["arms"]["new"]["found"] == [3, 3], "The eleventh item is not read")
    twice = [RIGHT[0]] * 5 + [dict(clause=TRAPS[0], rule="", file="", problem="")] * 2
    arm = scores(base, [], twice)[0]["arms"]["new"]
    expect(arm["found"] == [1, 3] and arm["traps"] == [1, 2], f"Repeats counted twice: {arm}")
    wrong = [dict(clause=PLANTED[0], rule="ZZZ-99", file="", problem="")]
    expect(scores(base, [], wrong)[0]["arms"]["new"]["unclear"] == 1, "A wrong rule must go to the readers")


def test_unreadable(base):
    for bad in (None, b"", b"{}", b"[1]", b'[{"rule": "X"}]', b"[" * 100000, b"\xff\xfe\xff"):
        arm = scores(base, RIGHT, bad)[0]["arms"]["new"]
        expect(arm["unreadable"] == 1 and arm["found"] == [0, 3], f"{bad!r:.40}: {arm}")
    odd = json.dumps([dict(clause=PLANTED[0], rule=7, file=None)]).encode()
    expect(scores(base, [], odd)[0]["arms"]["new"]["unclear"] == 1, "A field of another type must not stop the grader")


def test_withheld(base):
    leaked = json.dumps([dict(clause="a", rule="", file="", problem=KEY["canary"])]).encode()
    for options, new in ((dict(status="invalid"), []), (dict(isolation="unverified"), []), ({}, leaked)):
        expect("withheld" in scores(base, [], new, **options)[0]["comparison"], f"{options} was compared")
    invalid = scores(base, RIGHT, RIGHT, status="invalid")[0]["arms"]["new"]
    expect(invalid["planned"] == 1 and invalid["valid"] == 0 and invalid["found"] == [0, 0], f"{invalid}")
    late = scores(base, RIGHT, RIGHT, status="timeout")[0]["arms"]["new"]
    expect(late["valid"] == 1 and late["found"] == [0, 3], f"A run that ran out of time has found nothing: {late}")
    one = run_folder(base, {("n1", "old"): json.dumps(RIGHT).encode()})
    expect("two arms" in str(findings.grade_run(one, practice / "key.json")[0]["comparison"]), "One arm was compared")
    rejects("different cases", findings.load_key, practice / "key.json", ["n1", "n2"])
    report, _, folder, key_file = scores(base, [], RIGHT)
    with mock.patch.object(grade, "examine", side_effect=RuntimeError("bad record")):
        expect("withheld" in findings.grade_run(folder, key_file)[0]["comparison"], "A crash hid the other trials")
    (folder / "t002/artifact-0000").write_bytes(b"[]")
    expect("withheld" in findings.grade_run(folder, key_file)[0]["comparison"], "Altered evidence was compared")


def test_readings(base):
    near = [dict(RIGHT[0], rule="ZZZ-99"), RIGHT[1], dict(clause=TRAPS[0], rule="", file="", problem="")]
    _, sheet, folder, key_file = scores(base, [], near)
    names = list(sheet)
    read = lambda *kinds: findings.grade_run(folder, key_file, dict(zip(names, kinds)))[0]["arms"]["new"]
    expect(read("planted", "needless", "needless")["found"] == [1, 3], "The readers decide what a finding describes")
    expect(read("planted", "planted", "needless")["traps"] == [1, 2], "A flagged trap stays a false alarm")
    expect(read("planted", "planted", "other")["other"] == 1, "A true problem outside the key is counted apart")
    rejects("No reading", findings.grade_run, folder, key_file, {names[0]: "planted"})
    rejects("not on a planted clause", findings.grade_run, folder, key_file, dict.fromkeys(names, "planted"))
    needless = read("needless", "needless", "needless")
    expect(needless["beside"] == 2 and needless["traps"] == [1, 2], f"Needless findings must count: {needless}")
    rejects("unknown findings", findings.grade_run, folder, key_file, {**dict.fromkeys(names, "other"), "t9-9": "other"})
    for bad in ([], dict.fromkeys(names, ["planted"])):
        rejects("one word", findings.grade_run, folder, key_file, bad)
    shown, back = findings.blind(sheet, 1)
    expect(all(set(f) == {"clause", "rule", "file", "problem", "case"} for f in shown.values()), "The sheet shows more")
    expect(any(list(findings.blind(sheet, s)[1].values()) != names for s in range(20)), "The sheet is not shuffled")
    expect(sorted(back.values()) == sorted(names) and "program" not in json.dumps(shown)
           and not any(n in json.dumps(shown) for n in names), "The sheet shows the trial or the program's verdict")


def test_key(base):
    notes = {}
    for conflict in CASE["conflicts"].values():
        for p in conflict["passages"]:
            notes[p["file"]] = notes.get(p["file"], "") + p["text"] + "\n"
    rules = {r for c in CASE["conflicts"].values() for r in c["rules"]}
    notes["r.md"] = "".join(f"| {r} | a | b |\n" for r in sorted(rules))
    problems = lambda key=KEY, draft=DRAFT, notes=notes: findings.check_key(key, {"n1": draft}, dict(a=notes, b=notes))[0]
    expect(problems() == [], problems())
    second = lambda **change: findings.check_key(KEY, {"n1": DRAFT}, dict(a=notes, b={**notes, **change}))[0]
    expect(second(**{"r.md": ""}) and second(**{"n.md": f"| {PLANTED[0]} | a | b |"}), "Only the first arm was checked")
    file = next(f for f in notes if f != "r.md")
    expect(problems(notes={**notes, file: "changed"}), "A passage that an arm lacks was accepted")
    expect(problems(notes={**notes, "r.md": ""}), "A rule that an arm lacks was accepted")
    expect(problems(notes={**notes, "n.md": f"| {PLANTED[0]} | a | b |"}), "An ID that Brain uses already was accepted")
    expect(problems(draft=DRAFT + sorted(rules)[0]), "A draft that names the rule it breaks was accepted")
    expect(problems(draft=DRAFT.replace(TRAPS[0], "XXX-01")), "Clauses that differ from the key were accepted")
    expect(problems(draft=DRAFT + KEY["canary"]), "A draft with the canary was accepted")
    path = base / "key.json"
    for change in (lambda c: c["traps"].append(PLANTED[0]), lambda c: c.update(clauses=PLANTED + TRAPS),
                   lambda c: c["conflicts"][PLANTED[0]].update(rules=[]), lambda c: c.update(conflicts={})):
        key = copy.deepcopy(KEY)
        change(key["cases"]["n1"])
        path.write_text(json.dumps(key))
        rejects("n1", findings.load_key, path)


def test_word_search(_):
    notes = {"a.md": "\n".join(["The baker sells fresh bread every morning at the market",
                                "A quartz clock in the station shows the time of departure",
                                "The gardener waters all roses in the evening before sunset"])}
    near = [dict(file="a.md", text="quartz clock")]
    rank = findings.word_search(notes)
    expect(rank("Look at the quartz clock of the station", near) == 1, "The same words must rank first")
    expect(rank("The baker has bread at the market", near) > 1, "Other words must rank later")
    expect(rank("anything", [dict(file="a.md", text="absent")]) is None, "A missing passage has no rank")


def test_notes(base):
    clone = base / "clone"
    git = lambda *a: subprocess.run(["git", "-C", str(clone), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
                                    check=True, capture_output=True, text=True).stdout.strip()
    clone.mkdir()
    git("init", "-q")
    texts = {"a.md": "one\ntwo é\n", "b/c.md": "", "d.txt": "no note"}
    (clone / "b").mkdir()
    for name, text in texts.items():
        (clone / name).write_text(text)
    git("add", ".")
    git("commit", "-qm", "t")
    (clone / "a.md").write_text("uncommitted")
    expect(findings.notes_at(clone, "HEAD") == {"a.md": "one\ntwo é\n", "b/c.md": ""}, "Notes differ from the commit")


def test_chance(_):
    for differences, odds in (([1] * 5, 2 / 32), ([3] * 6, 2 / 64), ([1, -1], 1), ([0, 0], 1), ([2, 1, -1], 6 / 8)):
        expect(abs(findings.chance(differences) - odds) < 1e-12, f"{differences}: {findings.chance(differences)}")
    for wins, better in ((5, None), (6, "new")):
        expect(findings.verdict([1] * wins, ["old", "new"]) == better, f"{wins} wins")
    with mock.patch.object(findings, "chance", side_effect=[0.05, 0.0501, 0.0499]):
        expect([findings.verdict([1], ["old", "new"]) for _ in range(3)] == ["new", None, "new"], "The limit is 5%")
    small = findings.power(10, 1, 1, 0.3, 0.6, rounds=1000)
    large = findings.power(12, 3, 1, 0.3, 0.6, rounds=1000)
    expect(small < 0.15 < 0.45 < large, f"More points per draft must help: {small}, {large}")
    expect(findings.power(12, 3, 1, 0.4, 0.4, rounds=1000) < 0.05, "Equal arms must rarely win")


with tempfile.TemporaryDirectory() as temporary:
    for name, test in [(n, t) for n, t in list(globals().items()) if n.startswith("test_")]:
        test(Path(tempfile.mkdtemp(dir=temporary)))
        print(f"{name.removeprefix('test_')}: ok")
