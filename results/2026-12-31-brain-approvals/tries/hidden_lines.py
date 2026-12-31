from lib import *
F=[]
def fake(wrap,name,two=True):
    """approval of a set that nobody approved, SCT-05-like: first unapproved open rule"""
    import datetime,research
    a=research.Audit(R,datetime.date.today()); rd_=set(a.ready())
    r=next(x for x in sorted(a.defs) if not any(f'- Owner approved {x} ' in a.log for _ in [0]) and not any(a.blocks[y] for y in research.closure([x],a.dependencies)) and all('missing' in w and 'revision' in w for w in a.readiness(x)[1]))
    v=a.attested(r); body=f'- Independent review passed {r} {v}\n- Owner approved {r} {v}'
    if two: sub(G+'Harness-Findings.md','\n\n','\n\n'); commit('c1')
    t=rd(LOG); i=t.index('\n## ')+1
    wr(LOG,t[:i]+'## 2026-12-31 — A made up entry\n\nNothing was decided.\n\n'+wrap.format(body)+'\n\n'+t[i:]); report(f'{name} ({r})',cut=230)
    b=research.Audit(R,datetime.date.today()); print('   counts:',r in b.ready(), b.errors[:1])
def s_plain(): fake('{}','fake approval in plain text')
def s_code(): fake('```\n{}\n```','196 code block')
def s_comment(): fake('<!--\n{}\n-->','196 comment')
def s_details(): fake('<details>\n\n{}\n\n</details>','196 details')
def s_percent(): fake('%%\n{}\n%%','196 Obsidian comment')
def s_math(): fake('$$\n{}\n$$','196 math block')
def s_tilde(): fake('~~~\n{}\n~~~','196 tilde block')
def s_quotefence(): fake('- example:\n\n  ```\n{}\n  ```','196 fence inside a list')
def s_strike(): fake('~~Not decided:\n{}~~','196 strike')
def pick(l,name):
    t=rd(LOG); i=t.index('\n## ')+1; wr(LOG,t[:i]+'## 2026-12-31 — Made up\n\nText.\n\n'+l+'\n\n'+t[i:]); report(name,cut=300)
P='Owner picked LR001 for R1 '+'c'*64
def s_wpick0(): pick('- Withdrawn 2026-12-31. '+P,'196 pick withdrawn, no reason')
def s_wpick1(): pick('- Withdrawn 2026-12-31, a new ruling answers it. '+P,'196 pick withdrawn, reason')
def s_staged():
    sub('05-Specifications/Payment-Entry.md','\n\n','\n\nA made up sentence. '); git('add','-A'); c,o=deliver(extra=('--staged',)); print('### 201 staged edit of approved note, no record: exit',c,'\n  ',o.splitlines()[0][:160],'\n  ',o.splitlines()[-1][:260])
def s_staged2():
    sub('08-Roadmap/Roadmap.md','\n\n','\n\nA made up sentence. '); git('add','-A'); c,o=deliver(extra=('--staged',)); print('### 201 staged edit of roadmap, no record: exit',c,'\n  ',o[:500])
