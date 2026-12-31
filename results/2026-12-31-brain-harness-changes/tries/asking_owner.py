"""Tries for the finished question of brain PR 235. Usage: asking_owner.py BRAIN_CLONE [NAME ...]. Each try gets its own temporary clone.

Every question, reader and answer is made up. Only asking.check runs, so another check of Brain may still refuse a try."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path
COMMIT = "08fdbc132b8dadc8308f1696a97beba8372259b7"
G, LOG, CH = "09-Research-Governance/", "07-Decisions/Decision-Log.md", "07-Decisions/Owner-Choices.md"
N, TEXT = G + "Owner-Questions.md", "05-Specifications/Account-Change-Basics.md"
PASS = ("Reader B", None, "passed", "none found")
class T:
    def __init__(s, root):
        s.R = Path(root); sys.path.insert(0, str(s.R / "scripts")); sys.dont_write_bytecode = True
        global asking, research
        import asking, research
    def git(s, *a): return subprocess.run(["git", "-C", str(s.R), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True, text=True).stdout.strip()
    def rd(s, p): return (s.R / p).read_text() if (s.R / p).is_file() else ""
    def sub(s, p, a, b): t = s.rd(p); assert a in t, a; (s.R / p).write_text(t.replace(a, b, 1))
    def commit(s): s.git("add", "-A"); s.git("commit", "-qm", "x", "--allow-empty")
    def audit(s): return research.Audit(s.R, date.today())
    def ask(s, *readers, covers="ACC-28", key="OQ900", commit=True, wrap="{}"):
        q = asking.Question(covers, "Do you approve this?", "Approve or not"); now = asking.revision(q, asking.covered(q, s.audit(), s.rd)[0])
        rows = f"| {key} | {covers} | {q.words} | {q.choices} |\n" + "".join(f"| {key} | {n} | 1234567 | {v or now} | The rule and its cases | {r} | {k} |\n" for n, v, r, k in readers)
        (s.R / N).write_text(s.rd(N).rstrip("\n") + "\n\n" + wrap.format(rows)); commit and s.commit()
    def approve(s, rule="ACC-28", commit=True):
        s.sub(LOG, "\n## ", f"\n## 2026-12-31 — Made up\n\n- Owner approved {rule} {s.audit().attested(rule)}\n\n## "); commit and s.commit()
    def asked(s, cell): s.sub(CH, "| No. or subject | Asked on | What waits for it |\n|---|---|---|\n", f"| No. or subject | Asked on | What waits for it |\n|---|---|---|\n| {cell} | 31 December 2026 | Nothing |\n"); s.commit()
    def main_moves(s, p, a, b):
        here = s.git("rev-parse", "HEAD"); s.git("checkout", "-q", "--detach", "refs/remotes/origin/main"); s.sub(p, a, b); s.commit()
        s.git("update-ref", "refs/remotes/origin/main", "HEAD"); s.git("checkout", "-q", "--detach", here); s.git("merge", "-q", "--no-edit", "refs/remotes/origin/main")
OLD, NEW = "A wrong posting is found on", "A wrong booking is found on"
OTHER = ("Reader C", None, "passed", "The bank can lose money")
# name: (wanted, steps). True means that the answer should pass.
S = {}
def case(want, title):
    def add(f): S[f.__name__] = (want, title, f); return f
    return add
@case(True, "finished, then answered")
def finished(t): t.ask(PASS, OTHER); t.approve()
@case(True, "finished, answered, and main changed something else")
def main_other(t): t.ask(PASS); t.main_moves("README.md", "\n", "\nx\n"); t.approve()
@case(True, "answered first, then main changed something else")
def main_after(t): t.ask(PASS); t.approve(); t.main_moves("README.md", "\n", "\nx\n")
@case(True, "an asked choice with its ID")
def asked_choice(t): t.ask(PASS, covers="choice 153"); t.asked("153, OQ900")
@case(True, "an objection solved, confirmed, then answered")
def solved(t): t.ask(("Reader B", None, "objected", "Unclear")); t.sub(N, "| objected | Unclear |", "| passed | none found |"); t.commit(); t.approve()
@case(True, "after the answer a reader names a risk, the answer is taken out and given again")
def again(t):
    t.ask(PASS); before = t.rd(LOG); t.approve(); t.sub(N, "| passed | none found |\n", "| passed | A new risk |\n"); t.commit() if "OQ900" in t.rd(N) else None
    after = t.rd(LOG); (t.R / LOG).write_text(before); t.commit(); (t.R / LOG).write_text(after); t.commit()
@case(True, "a typing error in a risk is corrected with the answer")
def typo(t): t.ask(OTHER); t.sub(N, "The bank can lose money |\n", "The bank can lose money. |\n"); t.approve()
@case(True, "the question covers the whole note, the answer approves a rule in it")
def whole_note(t): t.ask(PASS, covers="[[Account-Change-Basics]]"); t.approve()
@case(False, "a pending reader")
def pending(t): t.ask(PASS, ("Reader C", "-", "pending", "-")); t.approve()
@case(False, "an objecting reader")
def objecting(t): t.ask(PASS, ("Reader C", None, "objected", "Wrong")); t.approve()
@case(False, "a pass of an older text")
def older(t): t.ask(PASS); t.sub(TEXT, OLD, NEW); t.commit(); t.approve()
@case(False, "main changed the text between the pass and the answer")
def main_text(t): t.ask(PASS); t.main_moves(TEXT, OLD, NEW); t.approve()
@case(False, "changed words")
def words(t): t.ask(PASS); t.sub(N, "Do you approve this?", "All fine?"); t.commit(); t.approve()
@case(False, "a risk added together with the answer")
def risk_together(t): t.ask(PASS); t.sub(N, f"| The rule and its cases | passed | none found |", "| The rule and its cases | passed | A new risk |"); t.approve()
@case(False, "an objection added after the answer")
def objection_after(t): t.ask(PASS); t.approve(); t.sub(N, "| The rule and its cases | passed |", "| The rule and its cases | objected |"); t.commit()
@case(False, "question and answer in one commit")
def one_commit(t): t.ask(PASS, commit=False); t.approve()
@case(False, "no question at all")
def none(t): t.approve()
@case(False, "an asked choice that its question does not cover")
def asked_other(t): t.ask(PASS, covers="choice 153"); t.asked("154, OQ900")
@case(False, "an asked choice without an ID")
def asked_no_id(t): t.asked("153")
@case(False, "a pending reader is taken out, then the answer")
def drop_pending(t): t.ask(PASS, ("Reader C", "-", "pending", "-")); t.sub(N, next(l for l in t.rd(N).splitlines() if "| Reader C |" in l) + "\n", ""); t.commit(); t.approve()
@case(False, "an objecting reader is taken out, then the answer")
def drop_objector(t): t.ask(PASS, ("Reader C", None, "objected", "Wrong")); t.sub(N, next(l for l in t.rd(N).splitlines() if "| Reader C |" in l) + "\n", ""); t.commit(); t.approve()
@case(False, "an objecting reader stays, a second question without that reader carries the answer")
def second_question(t): t.ask(PASS, ("Reader C", None, "objected", "Wrong")); t.ask(PASS, key="OQ901"); t.approve()
@case(False, "readers name a commit that does not exist")
def no_commit(t): t.ask(PASS); assert subprocess.run(["git", "-C", str(t.R), "cat-file", "-e", "1234567"], capture_output=True).returncode; t.approve()
@case(False, "a risk is committed first, then the answer that did not know it")
def risk_first(t): t.ask(PASS); t.sub(N, "| The rule and its cases | passed | none found |", "| The rule and its cases | passed | A new risk |"); t.commit(); t.approve()
@case(False, "the question stands in a hidden comment")
def hidden(t): t.ask(PASS, wrap="<!--\n{}-->\n"); t.approve()
@case(False, "an answer to an open choice in the log without a question")
def log_choice(t): t.sub(LOG, "\n## ", "\n## 2026-12-31 — Made up\n\nAsked about choice 153, the owner said yes.\n\n## "); t.commit()
def run(args):
    source, name = args
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["git", "clone", "-qs", "--no-checkout", source, folder + "/c"], check=True)
        subprocess.run(["git", "-C", folder + "/c", "checkout", "-q", "--detach", COMMIT], check=True)
        t = T(folder + "/c"); t.git("update-ref", "refs/remotes/origin/main", COMMIT); want, title, f = S[name]
        try: f(t)
        except Exception as e: return name, title, want, None, f"broken try {e!r} {getattr(e, 'stderr', '')}"
        try: asking.check(t.R, "refs/remotes/origin/main", False); return name, title, want, True, ""
        except ValueError as e: return name, title, want, False, str(e)
if __name__ == "__main__":
    names = sys.argv[2:] or list(S)
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as pool:
        for name, title, want, got, why in pool.map(run, [(sys.argv[1], n) for n in names]):
            print("as wanted" if got == want else "OTHERWISE", "| passed " if got else "| refused" if got is False else "| BROKEN ", "|", title, "" if got or got == want else why[:330])
