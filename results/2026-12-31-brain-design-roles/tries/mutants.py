"""Does Brain's own test notice a wrong law_only? Usage: mutants.py BRAIN_CLONE. Works on temporary copies."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(sys.argv[1]).resolve(); T = "test_research.HarnessTests.test_a_deferred_legal_question_is_asked_for_no_software"
M = [("unchanged", "", ""), ("support counts as read too", 's.method == "reference"', 's.method in {"reference", "support"}'), ("simulation counts as read too", 's.method == "reference"', 's.method in {"reference", "simulation"}'),
     ("sandbox counts as read too", 's.method == "reference"', 's.method in {"reference", "sandbox"}'), ("one read document is enough", "and all(s.method ==", "and any(s.method =="),
     ("the attempt of the document is no longer due", " | self.implementations[gap].keys()", ""), ("plans are ignored", "and not self.plans[gap]\n", "\n"), ("a question on behavior is ignored", 'q.kind != "behavior"', "True"),
     ("the class is ignored", 'self.register[gap][0] == "legal" and row', "row"), ("DEFER is ignored", 'and row.disposition == "DEFER"', ""), ("an unfinished DEFER is ignored", "and not self.simulation.tasks(gap) ", "")]
def run(m):
    with tempfile.TemporaryDirectory() as f:
        shutil.copytree(R, f + "/c", ignore=shutil.ignore_patterns(".git")); p = Path(f, "c/scripts/blockers.py"); t = p.read_text(); assert m[1] in t, m; p.write_text(t.replace(m[1], m[2], 1) if m[1] else t)
        return subprocess.run([sys.executable, "-B", "-m", "unittest", T], cwd=f + "/c/scripts", capture_output=True, text=True)
with ThreadPoolExecutor(4) as pool:
    for m, p in zip(M, pool.map(run, M)): print("test passes" if not p.returncode else "test fails " if "FAIL:" in p.stderr else "BROKEN", "|", m[0], "" if not p.returncode or "FAIL:" in p.stderr else p.stderr[-300:])
