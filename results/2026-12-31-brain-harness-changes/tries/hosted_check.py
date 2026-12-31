"""Tries for the base of the hosted check of brain PR 256 with real history. Usage: hosted_check.py BRAIN_CLONE PR255_COMMIT [NUMBER ...] [NUMBER ...]

PR255_COMMIT is the head of brain PR 255 before it took in PR 253. The merge that GitHub made then is built again here."""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SRC, PR = sys.argv[1:3]
OLD_MAIN, NEW_MAIN, NOW = "3bdb2c378e5810602a9668a57056e38e3fabec31", "a872d70cb3b0262c656dc1a01b9f0626a8d65870", "08fdbc132b8dadc8308f1696a97beba8372259b7"
MAIN = "refs/remotes/origin/main"; TEXT, LOG, F = "05-Specifications/Accessible-Service.md", "07-Decisions/Decision-Log.md", "09-Research-Governance/Harness-Findings.md"
REC = "\n- Task: Try the hosted check with an invented change. Counterexample: A made-up pull request adds one line. Disposition: Existing checks suffice. Evidence: `test_the_hosted_check_answers_only_for_its_own_change` holds the case. Resume: None.\n"
# The delivery check without its advice, which takes most of the time and stops nothing.
CHECK = "import sys;sys.path.insert(0,'scripts');import approvals,shift_left;approvals.warn=lambda *a:None;shift_left.check_diff(sys.argv[1])"
class C:
    def __init__(s, d): s.d = d; subprocess.run(["git", "clone", "-qs", "--no-checkout", SRC, d], check=True)
    def git(s, *a): return subprocess.run(["git", "-C", s.d, "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True, text=True).stdout.strip()
    def at(s, c): s.git("checkout", "-q", "--detach", c)
    def add(s, p, text): f = Path(s.d, p); f.write_text(f.read_text() + text)
    def commit(s): s.git("add", "-A"); s.git("commit", "-qm", "x", "--allow-empty"); return s.git("rev-parse", "HEAD")
    def merge(s, main, pr): s.at(main); s.git("merge", "-q", "--no-ff", "-m", "GitHub", pr); return s.git("rev-parse", "HEAD")
    def main(s, c): s.git("update-ref", MAIN, c)
    def check(s, base):
        p = subprocess.run([sys.executable, "-B", "-c", CHECK, base], cwd=s.d, capture_output=True, text=True); return p.returncode == 0, (p.stderr.strip().splitlines() or [""])[-1][:260]
    def attested(s, rule):
        return subprocess.run([sys.executable, "-B", "-c", f"import sys;sys.path.insert(0,'scripts');import research,datetime,pathlib;print(research.Audit(pathlib.Path('.').resolve(),datetime.date.today()).attested('{rule}'))"], cwd=s.d, capture_output=True, text=True).stdout.strip()
def real(c, base): c.merge(NEW_MAIN, PR); c.main(NEW_MAIN); return c.check(base)
def own(c, record, text_first, base=MAIN, newer=False, by_hand=False):
    c.at(NOW)
    if text_first: c.add(TEXT, "\nA made-up remark.\n"); c.commit()
    if record:
        if not text_first: c.add(TEXT, "\nA made-up remark.\n")
        t = Path(c.d, LOG); v = c.attested("ACS-01"); t.write_text(t.read_text().replace("\n## ", f"\n## 2026-12-31 — Made up\n\n- Independent review passed ACS-01 {v}\n\n## ", 1))
    c.add(F, REC); pr = c.commit(); c.at(NOW); c.add("README.md", "\nAnother pull request.\n"); c.add(F, REC.replace("Try the hosted", "Another try of the hosted").replace("adds one line", "adds a different line")) if newer else None; m = c.commit(); c.main(m)
    if by_hand: c.at(pr)
    else:
        subprocess.run(["git", "-C", c.d, "checkout", "-q", "--detach", m], check=True); Path(c.d, ".git/info/attributes").write_text("*.md merge=union\n"); c.merge(m, pr)
    if newer: here = c.git("rev-parse", "HEAD"); c.at(m); c.add("README.md", "\nA third one.\n"); c.main(c.commit()); c.at(here)
    return c.check(base)
def lone(c, others):
    """A change without a record of its own. Another pull request may bring one to main."""
    c.at(NOW); c.add("scripts/review.py", "\n# made up\n"); pr = c.commit(); c.at(NOW); c.add("README.md", "\nx\n"); others and c.add(F, REC); m = c.commit(); c.main(m); c.merge(m, pr); return c.check(MAIN)
T = [(False, "real merge of PR 255, compared with the event base as before", lambda c: real(c, OLD_MAIN)), (True, "real merge of PR 255, compared with main as now", lambda c: real(c, MAIN)),
     (True, "own review after its text, main moved", lambda c: own(c, True, True)), (True, "own review after its text, main moved again after the merge", lambda c: own(c, True, True, newer=True)),
     (False, "own review with its text in one commit", lambda c: own(c, True, False)), (False, "the same, main moved again after the merge", lambda c: own(c, True, False, newer=True)),
     (True, "by hand on a task branch behind main, honest", lambda c: own(c, True, True, by_hand=True)), (False, "by hand on a task branch, early review", lambda c: own(c, True, False, by_hand=True)),
     (False, "no record of its own", lambda c: lone(c, False)), (False, "no record of its own, another change brought one", lambda c: lone(c, True))]
def run(x):
    want, title, f = x
    with tempfile.TemporaryDirectory() as d:
        try: got, why = f(C(d + "/c"))
        except subprocess.CalledProcessError as e: return f"BROKEN | {title} {e.cmd} {e.stderr}"
    return f"{'as wanted' if got == want else 'OTHERWISE'} | {'passed ' if got else 'refused'} | {title} | {why}"
pick = [T[int(i)] for i in sys.argv[3:]] or T
with ThreadPoolExecutor(4) as pool: [print(x, flush=True) for x in pool.map(run, pick)]
