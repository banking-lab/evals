"""Tries for brain PR 242 in a throwaway clone. Usage: small_gaps.py BRAIN_CLONE (it is changed and reset)"""
import contextlib, io, re, subprocess, sys
from datetime import date
from pathlib import Path
R = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(R / "scripts")); sys.dont_write_bytecode = True
import release, research
CH = R / "07-Decisions/Owner-Choices.md"; keep = CH.read_text()
def vault(): p = subprocess.run([sys.executable, "-B", "scripts/check_vault.py"], cwd=R, capture_output=True, text=True); return "question" in p.stderr, p.returncode
assert vault() == (False, 0)
HEAD = "| No. | Question | Suggestion | If the answer is different | Where |\n|---|---|---|---|---|\n"; assert keep.count(HEAD) > 1
def try_(row, before=HEAD): CH.write_text(keep.replace(before, before + row + "\n", 1)); got = vault(); CH.write_text(keep); return got[0]
ASK = "| No. or subject | Asked on | What waits for it |\n|---|---|---|\n"
print("1. Numbers for the owner")
for want, title, row, before in [(True, "open number again", "| 153 | Another? | Yes | - | - |", HEAD), (True, "in bold", "| **153** | Another? | Yes | - | - |", HEAD), (True, "letter again", "- A1. Another?", HEAD + "\n"), (False, "under Asked and waiting", "| 153 | 31 December | - |", ASK),
        (False, "under Asked and waiting with an ID", "| 153, OQ900 | 31 December | - |", ASK), (False, "a new number", "| 999 | Another? | Yes | - | - |", HEAD), (True, "a number inside the answered range 146 to 148", "| 147 | Another? | Yes | - | - |", HEAD), (True, "a retired number (4)", "| 4 | Another? | Yes | - | - |", HEAD),
        (True, "two rows sum up overlapping ranges", "| 134 to 136 | Another? | Yes | - | - |", HEAD), (True, "with a full stop", "| 153. | Another? | Yes | - | - |", HEAD), (True, "with No.", "| No. 153 | Another? | Yes | - | - |", HEAD), (True, "two numbers in a row", "| 153, 154 | Another? | Yes | - | - |", HEAD), (True, "a leading zero", "| 0153 | Another? | Yes | - | - |", HEAD)]:
    b = before if before in keep else HEAD; got = try_(row, b); print("  ", "as wanted" if got == want else "OTHERWISE", "| refused |" if got else "| passed  |", title)
print("2. Searches for a legal gap")
audit = research.Audit(R, date(2026, 12, 31)); b = audit.blockers
def wants(gap): return sum("investigate " in t and "capability" in t for t in b.work(gap)[0])
print("   now:", {g: wants(g) for g in b.register if g in audit.gaps}); G = "G018"
def cond(title, change, undo): change(); print("  ", "as wanted" if wants(G) else "OTHERWISE", "|", wants(G), "searches asked |", title); undo(); assert not wants(G)
reg, row, qs = b.register[G], b.simulation.rows[G], b.investigations.questions[G]; q0 = next(iter(qs)); old = qs[q0]
cond("another class", lambda: b.register.__setitem__(G, ("policy", *reg[1:])), lambda: b.register.__setitem__(G, reg))
cond("no DEFER row", lambda: b.simulation.rows.pop(G), lambda: b.simulation.rows.__setitem__(G, row))
cond("an experiment instead of DEFER", lambda: b.simulation.rows.__setitem__(G, row._replace(disposition="EXPERIMENTAL_CONFIGURABLE")), lambda: b.simulation.rows.__setitem__(G, row))
cond("a question about behavior", lambda: qs.__setitem__(q0, old._replace(kind="behavior")), lambda: qs.__setitem__(q0, old))
study = next(iter(b.implementations["G002"].items())); plan = next(iter(b.plans["G002"].items()))
cond("a study", lambda: b.implementations[G].__setitem__(*study), lambda: b.implementations[G].clear())
cond("a plan", lambda: b.plans[G].__setitem__(*plan), lambda: b.plans[G].clear())
qs["Q999"] = old._replace(kind="operational", question="Does the software of the banks send a lost message again?"); print("   A question about software marked operational:", wants(G), "searches asked"); del qs["Q999"]
print("3. Rules without a place in the specification")
found = release.parts((R / release.NOTE).read_text(), audit.defs); full = [r for _, f, _ in found for r in f]
files = [R / p for p in release.TRACES if (R / p).is_file()]; texts = {f: f.read_text() for f in files}; print("   rules in full", len(full), "| untraced now", release.untraced(R, full))
from parallel import named_ids
def without(rule, extra=""):
    for f, t in texts.items(): f.write_text("\n".join(l for l in t.splitlines() if not (l.startswith("|") and rule in named_ids(l))) + "\n" + extra)
    out = rule in release.untraced(R, full); [f.write_text(t) for f, t in texts.items()]; return out
some = full[::9]; print("   removed from every table and named:", sum(without(r) for r in some), "of", len(some))
print("   named in prose only, still reported:", without("STK-01", "\nSTK-01 has no screen.\n"), "| a row that says it is missing, still reported:", without("STK-01", "\n| STK-01 | Nobody has drawn a screen for it yet |\n"), "| a wide range, still reported:", without("STK-01", "\n| STK-00 to STK-40 | See elsewhere |\n"))
for f, t in texts.items(): f.write_text("\n".join(l for l in t.splitlines() if not (l.startswith("|") and "STK-01" in named_ids(l))) + "\n")
p = subprocess.run([sys.executable, "-B", "scripts/release.py"], cwd=R, capture_output=True, text=True); print("   exit code with a rule missing:", p.returncode, "|", [l for l in p.stdout.splitlines() if "No table" in l]); [f.write_text(t) for f, t in texts.items()]
once = [r for r in full if sum(r in named_ids(l) for t in texts.values() for l in t.splitlines() if l.startswith("|")) == 1]; print("   rules named in one row only:", len(once))
for r in once[:14]: print("     ", r, [l[:170] for t in texts.values() for l in t.splitlines() if l.startswith("|") and r in named_ids(l)])
