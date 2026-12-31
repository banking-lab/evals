"""Build the 'without' commit: BASE minus the skill manage-product and the text that names it. Usage: without.py BRAIN_CLONE COMMIT. Writes loose objects only."""
import subprocess,sys,os,re,tempfile
R=sys.argv[1]; base=sys.argv[2]
env=dict(os.environ,GIT_INDEX_FILE=tempfile.mktemp(),GIT_AUTHOR_NAME='evals',GIT_AUTHOR_EMAIL='evals@example.invalid',GIT_COMMITTER_NAME='evals',GIT_COMMITTER_EMAIL='evals@example.invalid',GIT_AUTHOR_DATE='2026-12-30T00:00:00Z',GIT_COMMITTER_DATE='2026-12-30T00:00:00Z')
def g(*a,i=None): return subprocess.run(['git','-C',R,*a],input=i,capture_output=True,text=True,check=True,env=env).stdout
g('read-tree',base)
def edit(p,subs):
    t=g('show',f'{base}:{p}')
    for a,b in subs:
        assert t.count(a)==1,(p,a[:60],t.count(a)); t=t.replace(a,b)
    o=g('hash-object','-w','--stdin',i=t).strip(); g('update-index','--cacheinfo',f'100644,{o},{p}')
def line(p,start):
    l=[x for x in g('show',f'{base}:{p}').splitlines(True) if x.startswith(start)]; assert len(l)==1,(p,start,len(l)); return l[0]
g('update-index','--force-remove','.agents/skills/manage-product/SKILL.md')
edit('AGENTS.md',[(line('AGENTS.md','- To plan or review a release, milestone or task order'),'')])
edit('scripts/research.py',[('"ingest-directive manage-product shift-left','"ingest-directive shift-left')])
F='09-Research-Governance/Harness-Findings.md'
edit(F,[(line(F,'- Task: Give agents a method for steering the vision'),''),(line(F,'- Task: Correct the product manager skill'),'')])
tree=g('write-tree').strip()
print(g('commit-tree',tree,'-p',base,'-m','Evaluation only: without manage-product').strip())
