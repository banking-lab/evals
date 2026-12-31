"""What does the delivery check say about approvals when a change also adds a skill? Usage: new_skill.py BRAIN_CLONE. Temporary clones only."""
import re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
COMMIT = subprocess.run(["git", "-C", sys.argv[1], "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip(); LOG = "07-Decisions/Decision-Log.md"
def attempt(source, skill, what):
    with tempfile.TemporaryDirectory() as folder:
        R = Path(folder, "c"); subprocess.run(["git", "clone", "-qs", "--no-checkout", source, str(R)], check=True)
        git = lambda *a: subprocess.run(["git", "-C", str(R), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True, text=True)
        git("checkout", "-q", "--detach", COMMIT); git("update-ref", "refs/remotes/origin/main", COMMIT)
        if skill:
            p = R / "scripts/research.py"; t = p.read_text(); p.write_text(t.replace('SKILLS = "', 'SKILLS = "made-up-skill ', 1)); f = R / ".agents/skills/made-up-skill/SKILL.md"; f.parent.mkdir(); f.write_text("---\nname: made-up-skill\ndescription: Made up.\n---\n\n# Made up\n")
        log = R / LOG; t = log.read_text()
        if what == "withdraw": log.write_text(re.sub(r"^- Owner approved", "- Withdrawn 2026-12-31, made up for this try. Owner approved", t, count=1, flags=re.M))
        if what == "edit": f = R / "05-Specifications/Account-Change-Basics.md"; s = f.read_text(); assert "A wrong posting is found on" in s; f.write_text(s.replace("A wrong posting is found on", "A wrong booking is found on", 1))
        h = R / "09-Research-Governance/Harness-Findings.md"; h.write_text(h.read_text().rstrip("\n") + "\n- Task: Try a change of approvals beside a made-up skill. Counterexample: Tried whether the warnings on approvals still appear beside a skill. Disposition: Existing checks suffice. Evidence: [[Design-Review]] arrived with six skills in the same way. Resume: Nothing else waits for this.\n")
        git("add", "-A"); git("commit", "-qm", "x")
        p = subprocess.run([sys.executable, "-B", "scripts/shift_left.py", "delivery", "refs/remotes/origin/main"], cwd=R, capture_output=True, text=True); return p.returncode, [l[:330] for l in (p.stdout + p.stderr).splitlines() if l.strip()]
if __name__ == "__main__":
    src = str(Path(sys.argv[1]).resolve()); todo = [(s, w) for w in ("nothing", "withdraw", "edit") for s in (False, True)]
    with ThreadPoolExecutor(3) as pool:
        for (s, w), (c, out) in zip(todo, pool.map(lambda x: attempt(src, *x), todo)): print("exit", c, "| approvals:", w, "| with a new skill" if s else "| without one"); old = [l for l in out if "does not cover the current text" in l]; print("      approvals named as outdated:", len(old), "| with the changed place:", sum("Changed here" in l for l in old)); [print("     ", l[:200]) for l in out if l not in old and "send readers to text" not in l]
