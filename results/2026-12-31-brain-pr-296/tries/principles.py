"""Must each role judge a design against the principles of brain PR 296? Usage: principles.py BRAIN_CLONE (at aebe45f or later)
Part 1 compares who judges a principle with whom the table of changes calls. Part 2 runs made-up records and changed principles through Brain's checks."""
import re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "2026-12-31-brain-design-roles/tries"))
import design_review as d
R = Path(sys.argv[1]).resolve(); P = "04-Architecture/Design-Principles.md"; text = (R / P).read_text()
cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
judges = {c[0]: {j.strip().capitalize() for j in c[4].split(",")} for c in map(cells, text.splitlines()) if re.fullmatch(r"DP\d+", c[0])}
table = [cells(l) for l in (R / d.G / "Design-Review.md").read_text().split("## Who reviews what")[1].split("## The steps")[0].splitlines() if l.startswith("| ")][1:]
def called(s): return set(d.ROLES) if s.startswith("All") else {r for r in d.ROLES if r.lower() in s.lower()}
def main():
    print("1. Principles and their judges:", {k: sorted(v) for k, v in judges.items()})
    for change, who in table:
        c = called(who); print("  ", change, "->", sorted(c)); print("      judges not called:", {k: sorted(v - c) for k, v in judges.items() if v & c and v - c} if c else "-", "| nobody of its judges:", [k for k, v in judges.items() if not v & c] if c else "-")
    rows = lambda skip=(), broken="": "\n| Principle | Role | Answer | Place |\n|---|---|---|---|\n" + "".join(f"| {k} | {r} | {'broken' if k == broken else 'kept'} | [[First-Release-Architecture]] |\n" for k, v in judges.items() if k not in skip for r in sorted(v))
    ok = lambda extra: [d.note(finding="", verdict=d.DONE) + extra]
    d.S.clear(); d.S.update({"honest": (True, "every named judge answers for DP1 to DP13", ok(rows())), "skipped": (False, "DP7 is judged by nobody and not mentioned", ok(rows(["DP7"]))),
        "silent": (False, "no principle is mentioned at all", ok("")), "broken": (False, "DP5 is broken, and no finding says so", ok(rows(broken="DP5")))})
    print("2. Made-up records of a finished review")
    with ThreadPoolExecutor(4) as pool:
        for name, out in pool.map(lambda n: d.attempt(str(R), n), d.S):
            good = not any(c for _, c, _ in out); print("  ", "as wanted" if good == d.S[name][0] else "OTHERWISE", "| passes " if good else "| refused", "|", d.S[name][1]); [print("     ", n, *l) for n, _, l in out if l]
    print("3. The principles themselves are changed, without a word of the owner")
    line = next(l for l in text.splitlines() if l.startswith("| DP7 ")); last = cells(line)[4]
    changes = {"the row of DP7 is taken out": text.replace(line + "\n", ""), "DP7 has no judge": text.replace(line, line[:line.rindex(last)] + "- |"), "the owner's words in DP7 are changed": text.replace("Strong observability for each layer", "Some observability"), "DP7 is written down twice": text.replace(line, line + "\n" + line)}
    def change(item):
        with tempfile.TemporaryDirectory() as folder:
            C = Path(folder, "c"); subprocess.run(["git", "clone", "-qs", "--no-checkout", str(R), str(C)], check=True); g = lambda *a: subprocess.run(["git", "-C", str(C), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True)
            g("checkout", "-q", "--detach", d.COMMIT); g("update-ref", "refs/remotes/origin/main", d.COMMIT); assert item[1] != text; (C / P).write_text(item[1])
            h = C / d.G / "Harness-Findings.md"; h.write_text(h.read_text().rstrip("\n") + "\n- Task: Try a changed list of design principles. Counterexample: Tried whether a principle can change without an answer. Disposition: Existing checks suffice. Evidence: [[Design-Principles]] holds the changed row. Resume: Nothing else waits for this.\n")
            g("add", "-A"); g("commit", "-qm", "x"); return item[0], [(d.run(C, *a)) for a in (["scripts/shift_left.py", "delivery", "refs/remotes/origin/main"], ["scripts/check_vault.py"], ["scripts/research.py"])]
    with ThreadPoolExecutor(4) as pool:
        for title, out in pool.map(change, changes.items()): print("   passes " if not any(c for c, _ in out) else "   refused", "|", title, "| warnings that name the principles:", sum("WARNING" in l and "Design-Principles" in l for _, t in out for l in t.splitlines()), "| other warnings:", sum("WARNING" in l and "Design-Principles" not in l for _, t in out for l in t.splitlines()))
if __name__ == "__main__": main()
