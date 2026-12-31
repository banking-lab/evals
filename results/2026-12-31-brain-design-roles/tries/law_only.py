"""Tries for law_only of brain PR 283, in memory. Usage: law_only.py BRAIN_CLONE. No file of the clone changes."""
import sys
from datetime import date
from pathlib import Path
R = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(R / "scripts")); sys.dont_write_bytecode = True
import research
audit = research.Audit(R, date(2026, 12, 31)); b = audit.blockers; B = type(b); assert not audit.errors
new = B.law_only
def old(self, gap): return new(self, gap) and not self.implementations[gap]  # before PR 283 any study at all brought the searches back
TEST = ("investigate sandbox", "investigate open-source", "investigate integration-test", "document implementation evidence", "design comparable experiments")
def asked(gap): return sum(any(t.startswith(s) for s in TEST) for t in b.work(gap)[0])
def due(gap): return [t.split()[0] for t in b.work(gap)[0] if t.split()[0] in b.implementations[gap]]
print("1. Every open gap, old rule and new rule")
for g in sorted(b.register):
    if g not in audit.gaps: continue
    now = (new(b, g), asked(g), b.work(g)); B.law_only = old; was = (old(b, g), asked(g), b.work(g)); B.law_only = new
    print("  ", g, b.register[g][0], b.register[g][3], "| kinds of studies:", sorted({s.method for s in b.implementations[g].values()}), "| plans:", len(b.plans[g]),
          "| exempt", was[0], "->", now[0], "| test tasks", was[1], "->", now[1], "| same list:", was[2] == now[2])
G = "G004"; assert new(b, G) and asked(G) == 0
print("2. G004 with one thing changed. More than 0 means that tests are asked again")
reg, row, qs, q = b.register[G], b.simulation.rows[G], b.investigations.questions[G], next(iter(b.investigations.questions[G]))
def show(title, table, key, value):
    had, keep = key in table, table.get(key); table[key] = value; print("  ", asked(G), "|", title)
    if had: table[key] = keep
    else: del table[key]
for kind in ("policy", "behavior", "convention", "scheme", "regulation"): show(f"class {kind}", b.register, G, (kind, *reg[1:]))
show("an experiment instead of DEFER", b.simulation.rows, G, row._replace(disposition="EXPERIMENTAL_CONFIGURABLE"))
del b.simulation.rows[G]; print("  ", asked(G), "| no row in Simulation-Review"); b.simulation.rows[G] = row
show("a plan", b.plans[G], "X003", b.plans["G014"]["X003"])
for kind in ("behavior", "operational"): show(f"a question marked {kind}: does the software of the banks send a lost message again?", qs, "Q999", qs[q]._replace(kind=kind))
study = b.implementations[G]["I026"]
for m in ("sandbox", "open-source", "integration-test", "support", "controlled", "simulation"): show(f"a second study, marked {m}", b.implementations[G], "I999", study._replace(method=m))
print("3. Each real study of Brain put beside G004 with its own mark")
free, back = [], []
for g in sorted(b.implementations):
    for k, s in sorted(b.implementations[g].items()):
        b.implementations[G]["I999"] = s; (back if asked(G) else free).append((k, s.method, s.target)); del b.implementations[G]["I999"]
print("   tests asked again:", len(back), "| not asked:", len(free)); [print("     not asked:", *f) for f in free]
print("4. G014, where Brain still wants the tests answered")
st, pl = b.implementations["G014"], b.plans["G014"]; keep, plan = dict(st), dict(pl)
print("   as it is: exempt", new(b, "G014"))
for k in st: st[k] = st[k]._replace(method="reference")
print("   all studies marked reference: exempt", new(b, "G014")); pl.clear()
print("   and X003 taken out: exempt", new(b, "G014"), "| test tasks", asked("G014"), "| studies still due", due("G014"))
B.law_only = old; print("   the same with the old rule: exempt", old(b, "G014"), "| test tasks", asked("G014")); st.clear(); print("   old rule, all studies taken out: exempt", old(b, "G014")); B.law_only = new
st.update(keep); pl.update(plan)
