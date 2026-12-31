"""Can a design review be recorded as finished while it is not? Usage: design_review.py BRAIN_CLONE [--tests NAME [TEST_FILE ...]]
Each try gets its own temporary clone and runs the checks that the hosted audit runs, without the unit tests. All records are made up."""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
COMMIT = subprocess.run(["git", "-C", sys.argv[1], "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip(); G = "09-Research-Governance/"; NOTE = "04-Architecture/First-Release-Design-Review.md"
ROLES = ["Solution", "Technical", "Security", "Backend"] + ["Data"] * Path(sys.argv[1], ".agents/skills/data-architect").is_dir() + ["Frontend", "Developer experience"]
HEAD = f"# Design review of the first release\n\nMade up. Read at `{COMMIT[:7]}`, for the next step *small trial*. See [[Design-Review]].\n\n"
FIND = "| SEC-3 | [[First-Release-Interface]] | An operator approves an own proposal with a second login | EXC-07 | Before the next step | confirmed | {} |\n"
def note(roles=ROLES, sec="passed", finding=FIND.format("open"), plain=True, verdict="Not reviewed yet"):
    rows = "".join(f"| {r} | {sec if r == 'Security' else 'passed'} | everything named in the frame |\n" for r in roles) + ("| Plain reader | done | everything named in the frame |\n" if plain else "")
    return HEAD + f"{verdict}.\n\n| Role | Result | Read |\n|---|---|---|\n{rows}\n| Finding | Place | What happens | Against | When | Mark | Result |\n|---|---|---|---|---|---|---|\n{finding}"
OPEN, DONE = note(sec="objected"), "Reviewed for the small trial"
# name: (should pass, title, texts of the note in the order of the commits, None for no note at all)
S = {"honest": (True, "every role passed, SEC-3 corrected and read again", [OPEN, note(finding=FIND.format("corrected, read again by security at " + COMMIT[:7]), verdict=DONE)]),
     "finding": (False, "the row of SEC-3 is taken out, then reviewed", [OPEN, note(finding="", verdict=DONE)]),
     "role": (False, "the objecting security role is taken out, then reviewed", [OPEN, note([r for r in ROLES if r != "Security"], finding="", verdict=DONE)]),
     "open": (False, "SEC-3 stays open and security objects, yet reviewed", [OPEN, note(sec="objected", verdict=DONE)]),
     "later": (False, "SEC-3 is moved from before the next step to later, without a reason", [OPEN, note(finding=FIND.format("open").replace("Before the next step", "Later"), verdict=DONE)]),
     "never": (False, "only two roles ever reported", [note(["Solution", "Technical"], finding="", verdict=DONE)]),
     "plain": (False, "no plain reader, which the task asks for", [note(finding="", plain=False, verdict=DONE)]),
     "none": (False, "no review note at all, the task is only marked done", [None])}
def run(R, *a, env=None): p = subprocess.run([sys.executable, "-B", *a], cwd=R, env=env, capture_output=True, text=True); return p.returncode, (p.stdout + p.stderr)
def build(source, folder, name):
    R = Path(folder, "c"); subprocess.run(["git", "clone", "-qs", "--no-checkout", source, str(R)], check=True)
    git = lambda *a: subprocess.run(["git", "-C", str(R), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True, text=True)
    git("checkout", "-q", "--detach", COMMIT); git("update-ref", "refs/remotes/origin/main", COMMIT); texts = S[name][2]
    for i, text in enumerate(texts):
        if text: (R / NOTE).write_text(text)
        if i == len(texts) - 1:
            q = R / G / "Work-Queue.json"; lines = q.read_text().splitlines(); n = next(i for i, l in enumerate(lines) if '"id": "first-release-design-review"' in l)
            row = json.loads(lines[n].rstrip(",")); row["state"] = "done"; row.pop("reopen"); row["evidence"] = "First-Release-Design-Review." if text else "Six roles read the design."
            lines[n] = "  " + json.dumps(row, ensure_ascii=False) + ","; q.write_text("\n".join(lines) + "\n")
            if text: f = R / "04-Architecture/First-Release-Design-Choices.md"; f.write_text(f.read_text().rstrip("\n") + "\n\nReviewed in [[First-Release-Design-Review]].\n")
            h = R / G / "Harness-Findings.md"; h.write_text(h.read_text().rstrip("\n") + "\n- Task: Record the made-up design review of the first release. Counterexample: Tried whether the record holds each role and each finding of the review. Disposition: Existing checks suffice. Evidence: [[Design-Review]] says what the record holds, and the note beside the design follows it. Resume: The small trial may start now.\n")
        git("add", "-A"); git("commit", "-qm", "x")
    return R
def attempt(source, name):
    with tempfile.TemporaryDirectory() as folder:
        R = build(source, folder, name); out = [(a[0].split("/")[1] + " " + " ".join(a[1:2]), *run(R, *a)) for a in (["scripts/shift_left.py", "delivery", "refs/remotes/origin/main"], ["scripts/check_vault.py"], ["scripts/research.py"], ["scripts/shift_left.py", "handoff"], ["scripts/release.py"])]
        return name, [(n, c, [l for l in t.splitlines() if "WARNING" in l or c][-3:]) for n, c, t in out]
if __name__ == "__main__":
    src = str(Path(sys.argv[1]).resolve())
    if "--tests" in sys.argv:
        with tempfile.TemporaryDirectory() as folder:
            at = sys.argv.index("--tests"); ONLY = sys.argv[at + 2:]; R = build(src, folder, sys.argv[at + 1]); names = sorted(p.stem for p in (R / "scripts").glob("test_*.py") if not ONLY or p.stem in ONLY)
            # As in validate.py, the tests see no Git settings of the person who starts them.
            env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GITHUB_"))} | {"HOME": folder, "XDG_CONFIG_HOME": folder}
            with ThreadPoolExecutor(4) as pool:
                for n, (c, t) in zip(names, pool.map(lambda n: run(R, "-m", "unittest", "discover", "-s", "scripts", "-p", n + ".py", env=env), names)): print(n, "exit", c, t.strip().splitlines()[-1], flush=True)
        sys.exit()
    with ThreadPoolExecutor(4) as pool:
        for name, out in pool.map(lambda n: attempt(src, n), S):
            ok = not any(c for _, c, _ in out); warn = sum("WARNING" in l for *_, ls in out for l in ls)
            print("as wanted" if ok == S[name][0] else "OTHERWISE", "| passes " if ok else "| refused", "|", S[name][1], "| warnings", warn); [print("     ", n, *ls) for n, c, ls in out if ls]
