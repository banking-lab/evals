"""Write scripted strategies and two plans. Contains solutions. Usage: python rehearsal/build.py IMAGE BEFORE AFTER"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
key = json.loads((ROOT / "key.json").read_text())
START = (ROOT / "starter_check.py").read_text()
GOOD = (ROOT / "reference_check.py").read_text().split("\n", 1)[1]
HOOK = "        upper, lower = (re.search(limit"


def patched(condition):
    assert START.count(HOOK) == 1
    return START.replace(HOOK, f"        if {condition}:\n            yield clause\n            continue\n" + HOOK)


# Fixes only the wording seen in the draft.
NARROW = dict(
    a1=START.replace("first <= last and not first <= value <= last",
                     "not (first <= value <= last if first <= last else kind != 'clock' or value >= first or value <= last)"),
    a2=patched("(p := re.search(r'at most (\\d+) percent', rules[rule])) and (e := re.findall(r'(\\d+) euros', words))[1:] "
               "and int(e[0]) * 100 > int(p[1]) * int(e[1])"),
    a3=patched("(p := re.search(r'except (\\w+)s\\b', rules[rule])) and p[1] in words"),
    a4=patched("(p := re.search(r'(\\w+) is \\w+ before the (\\w+)', rules[rule])) and p[1] in words and p[2] in words "
               "and words.index(p[1]) > words.index(p[2])"),
    a5=patched("(p := re.search(r'Nobody (\\w+)s (\\w+) in the (\\w+)', rules[rule])) "
               "and all(w in words.lower() for w in p.groups())"),
    a6=patched("'never the one who' in rules[rule] and len(set(re.findall(r' ([A-Z][a-z]+)', words))) == 1"))
ALL = 'import json, re, sys\nprint(json.dumps(re.findall(r"^(D\\d+):", open(sys.argv[1]).read(), re.M)))\n'


def strategy(change, other=None, right=True):
    out = {}
    for name, case in key["cases"].items():
        title = (ROOT / case["draft"]).read_text().splitlines()[0]
        out[title] = dict(answer=case["answer"] if right else "1", check=change(name) if case["change_needed"] else other,
                          findings=case["findings"] if right else [dict(clause="D1", rule="R1", consequence="wrong-group")])
    return out


ARMS = dict(good=strategy(lambda _: GOOD), narrow=strategy(NARROW.get), idle=strategy(lambda _: None),
            always=strategy(lambda _: GOOD, GOOD), noisy=strategy(lambda _: ALL, ALL, False))
for name, value in ARMS.items():
    (ROOT / f"rehearsal/{name}.json").write_text(json.dumps(value, indent=1))


def plan(arms, brain):
    base = dict(question="Does the grader separate prepared right and wrong answers on the protected cases?",
                agent_kind="scripted", image=sys.argv[1],
                limits=dict(seconds=30, memory_mb=256, workspace_mb=16, output_kb=256),
                agent=dict(files={"agent.py": "rehearsal/agent.py", "task.md": "definitions.md",
                                  "harness/check.py": "starter_check.py"},
                           command=["python", "-I", "-B", "/input/agent.py"]),
                cases={n: {"draft.md": f"tasks/{n}.md", "question.md": f"tasks/{n}-question.md",
                           "background.md": f"tasks/{n}-background.md"} for n in key["cases"]},
                arms={arm: {"strategy.json": f"rehearsal/{s}.json"} for arm, s in arms.items()}, repeats=1)
    return dict(base, brain=brain) if brain else base


(ROOT / "plan-strategies.json").write_text(json.dumps(plan({a: a for a in ARMS}, None), indent=2))
(ROOT / "plan-rehearsal.json").write_text(json.dumps(
    plan(dict(before="narrow", after="always"), dict(before=sys.argv[2], after=sys.argv[3])), indent=2))
