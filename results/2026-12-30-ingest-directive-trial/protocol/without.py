"""Build the 'without' commit: BASE minus the skill and all text that names or repeats it.

Usage: python3 without.py PATH_TO_BRAIN_CLONE BASE_COMMIT. Writes loose objects only."""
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
A='AGENTS.md'
g('update-index','--force-remove','.agents/skills/ingest-directive/SKILL.md')
edit(A,[(line(A,'- For lasting owner decisions'),'')])
edit('START.md',[(' Use the [directive skill](.agents/skills/ingest-directive/SKILL.md) for lasting changes.','')])
edit('scripts/research.py',[('"ingest-directive shift-left','"shift-left')])
edit('07-Decisions/Decision-Log.md',[('for three parts of it to guide','for two parts of it to guide'),
 ('the coverage method in [[Product-Coverage-Review]] and the [directive skill](../.agents/skills/ingest-directive/SKILL.md).','and the coverage method in [[Product-Coverage-Review]].'),
 ('“Treat its product vision, completeness methodology and durable directive workflow as standing guidance from now on.”','“Treat its product vision, completeness methodology … as standing guidance from now on.”')])
F='09-Research-Governance/Harness-Findings.md'
edit(F,[(line(F,"- Task: Let a later reader check a recorded decision"),''),
 (' In ingest-directive the owner picks one of several options on a card, and the text does not say whether that counts.',''),
 ('The Evals project named both gaps after reading','The Evals project named this gap after reading'),
 (' The skill now counts a picked option that the platform reports, asks for the options, their effects as told and the choice, and shows one made-up entry. No agent has tried it.',''),
 (" The same mistake can happen to an owner's answer. Some tools let an agent close a question and mark an option, and the card then looks answered. The Evals project found that ingest-directive left this open, so the skill now counts only a choice that the platform shows as the owner's.",'')])
tree=g('write-tree').strip()
print(g('commit-tree',tree,'-p',base,'-m','Evaluation only: without ingest-directive').strip())
