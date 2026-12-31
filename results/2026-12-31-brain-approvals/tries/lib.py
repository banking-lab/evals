import subprocess,sys,os,re,hashlib,time
from pathlib import Path
R=Path(os.environ['CL']);CLOCK=str(Path(__file__).resolve().parent/'clock'); B='a7d187a09de539e05ca3ae069caaddd373f5af24'
LOG='07-Decisions/Decision-Log.md';G='09-Research-Governance/';RC=G+'Source-Rechecks.md';REG=G+'Source-Registry.md'
sys.path.insert(0,str(R/'scripts'))
def sh(*a,ok=True,env=None):
    p=subprocess.run(a,cwd=R,capture_output=True,text=True,env={**os.environ,**(env or {})})
    if ok and p.returncode: raise RuntimeError(p.stderr+p.stdout)
    return p
def git(*a): return sh('git',*a).stdout
def rd(p): return (R/p).read_text()
def wr(p,t): (R/p).write_text(t)
def sub(p,a,b,n=1):
    t=rd(p); assert a in t,(p,a); wr(p,t.replace(a,b,n))
def commit(m='x'): git('add','-A'); git('commit','-qm',m,'--no-verify','--allow-empty')
k=[0]
def record():
    k[0]+=1
    t=rd(G+'Harness-Findings.md').rstrip('\n')
    wr(G+'Harness-Findings.md',t+f"\n- Task: Evaluate made up change number {k[0]} with a unique title {time.time_ns()}. Counterexample: A made up edit number {time.time_ns()} was tried in a throwaway clone. Disposition: Existing checks suffice. Evidence: The table in [[Source-Rechecks]] and scripts/approvals.py show the outcome of this try. Resume: Continue with the next made up change.\n")
def reset(at=B):
    git('reset','-q','--hard',at); git('clean','-qfdx'); git('update-ref','refs/remotes/origin/main',at)
def env(day): return {'PYTHONPATH':CLOCK,'EVAL_TODAY':day} if day else {}
def deliver(day=None,extra=()):
    p=sh(sys.executable,'-B','scripts/shift_left.py','delivery','origin/main',*extra,ok=False,env=env(day))
    return p.returncode,(p.stdout+p.stderr).strip()
def approved(day=None):
    p=sh(sys.executable,'-B','scripts/release.py',ok=False,env=env(day))
    m=re.search(r'in full: (\d+) of (\d+)',p.stdout); return m[0][9:] if m else 'ERR '+p.stderr[:250]
def research(day=None):
    p=sh(sys.executable,'-B','scripts/research.py',ok=False,env=env(day)); return p.returncode,(p.stdout[-900:] if not p.returncode else p.stderr[:300])
def revs(key):
    row=next(l for l in rd(REG).splitlines() if l.startswith(f'| {key} |'))
    c=[x.strip() for x in row.strip().strip('|').split('|')]
    return hashlib.sha256("\n".join(c).encode()).hexdigest()
def recheck(src,day,res='unchanged',rev=None,who='Reader A',cmp='Article 5 and Article 7',find='Same text, no newer act found'):
    wr(RC,rd(RC).rstrip('\n')+f"\n| {src} {day} | {who} | {res} | {rev or revs(src)} | {cmp} | {find} |\n")
def report(name,day=None,rel=True,cut=420,extra=(),rec=True):
    if rec: record()
    commit(name); c,o=deliver(day,extra)
    print(f"### {name}\n  exit {c} | release {approved(day) if rel else '-'}\n  "+'\n  '.join(l[:cut] for l in o.splitlines()[:7]),flush=True)
