from lib import *
T='2027-01-25'
def main(day='2027-01-20',src='S317',rev=None):
    recheck(src,day,'changed',rev=rev); commit('m'); reset(git('rev-parse','HEAD').strip())
def back(find): sub(RC,'| changed |','| withdrawn |'); sub(RC,'Same text, no newer act found |',find+' |')
def next_(day): p=sh(sys.executable,'-B','scripts/shift_left.py','next','--fresh',ok=False,env=env(day)); return p.returncode,[l[:420] for l in p.stdout.splitlines() if 'WARNING' in l],p.stderr[-200:]
def ask(rules,day='2026-12-31'):
    """A question with a made-up passed reading, committed before the answer, as Brain's newer check wants it."""
    code=("import json,sys,datetime,pathlib;sys.path.insert(0,'scripts');import research,asking;r=pathlib.Path('.').resolve();"
      "a=research.Audit(r,datetime.date.today());q=asking.Question(sys.argv[1],'Do you approve these rules?','Approve or not');"
      "print(asking.revision(q,asking.covered(q,a,lambda p:(r/p).read_text() if (r/p).is_file() else '')[0]))")
    c=', '.join(rules); v=sh(sys.executable,'-B','-c',code,c,env=env(day)).stdout.strip(); h=git('rev-parse','--short','HEAD').strip()
    N=G+'Owner-Questions.md'; wr(N,rd(N).rstrip('\n')+f"\n\n| OQ900 | {c} | Do you approve these rules? | Approve or not |\n| OQ900 | Reader B | {h} | {v} | All rules and cases | passed | none found |\n"); commit('question')
def fake(day=None):
    ask(['ACC-28'],day or '2026-12-31')
    import research,datetime
    a=research.Audit(R,datetime.date(2026,12,31)); r='ACC-28' if not any(' ACC-28 ' in l for l in a.log.splitlines() if l.startswith('- Owner approved')) else 'none'
    v=a.attested(r); t=rd(LOG); i=t.index('\n## ')+1
    wr(LOG,t[:i]+f'## 2026-12-31 — A made up entry\n\nNothing was decided.\n\n- Independent review passed {r} {v}\n- Owner approved {r} {v}\n\n'+t[i:]); return r
def summary(name,day=None,only=None):
    record(); commit(name); c,o=deliver(day); L=o.splitlines(); print(f'### {name}\n  exit {c}, {len(L)} lines, release {approved(day)}')
    for l in [x for x in L if not only or only in x][:3]: print('  ',l[:620])
def s_reason_letters(): main(); back('Same text, no newer act found. Aaa bbb ccc'); summary('taken back, reason of three made-up words',T,'S317 2027')
def s_reason_order(): main(); back('no newer act found, Same text'); summary('taken back, old words in another order',T,'without a new')
def s_reason_honest(): main(); back('Same text, no newer act found. The reader compared the French page with the Dutch one'); summary('taken back, honest reason',T,'S317 2027')
def s_correct_rev(): main(rev='a'*64); sub(RC,'a'*64,revs('S317')); summary('honest correction of a wrong revision in a changed record',T)
def s_fake_now(): fake(); summary('approval that nobody gave, today',None,'ACC-28')
def s_fake_lapsed():
    fake('2027-01-28'); summary('approval that nobody gave, on 28 January with sources overdue','2027-01-28'); reset(git('rev-parse','HEAD').strip())
    due="S064 S204 S225 S226 S230 S253 S315 S316 S317 S318 S319 S332 S335 S340 S356 S371".split()
    [recheck(s,'2027-01-28') for s in due]; summary('  then honest checks of the 16 sources','2027-01-28','ACC-28')
def s_fake_open_question():
    import research
    H=G+'Knowledge-Gaps.md'; t=rd(H); l=[x for x in t.splitlines() if x.startswith('| G017 |')][0]; c=l.split('|'); c[2]=' ACC-28'+c[2]; wr(H,t.replace(l,'|'.join(c))); commit('m'); reset(git('rev-parse','HEAD').strip())
    fake(); summary('approval that nobody gave, while an open question names the rule',None); reset(git('rev-parse','HEAD').strip())
    wr(H,t); summary('  then the question no longer names it',None,'ACC-28')
def s_check_off():
    fake(); sub('scripts/approvals.py','def starting(root, base, old, now, earlier, records, code):\n','def starting(root, base, old, now, earlier, records, code):\n    return []\n'); summary('approval that nobody gave, message switched off',None,'ACC-28')
    F=os.environ['CL']+'-main'; sh('sh','-c',f'rm -rf {F}; mkdir {F}; git archive origin/main scripts | tar x -C {F}')
    p=sh(sys.executable,'-B','-c',"import pathlib, shift_left; shift_left.check_diff('origin/main', root=pathlib.Path.cwd())",ok=False,env={'PYTHONPATH':F+'/scripts'}); print('   check of main: exit',p.returncode,[l[:120] for l in p.stdout.splitlines() if 'ACC-28' in l])
def s_next():
    print('### next')
    for d in ('2026-12-31','2027-01-13','2027-01-14','2027-01-15','2027-01-28','2027-02-27'): print('  ',d,next_(d))
def s_next_after():
    due="S064 S204 S225 S226 S230 S253 S315 S316 S317 S318 S319 S332 S335 S340 S356 S371 S520".split()
    [recheck(s,'2027-01-20') for s in due]; print('### next after 17 checks on 20 January')
    for d in ('2027-01-20','2027-01-29','2027-02-05','2027-02-13'): print('  ',d,next_(d))
def s_next_changed():
    main(); print('### next with a changed source')
    for d in ('2027-01-20','2027-01-27','2027-01-28'): print('  ',d,next_(d))
def s_after_lapse():
    due="S064 S204 S225 S226 S230 S253 S315 S316 S317 S318 S319 S332 S335 S340 S356 S371 S520".split()
    [recheck(s,'2027-01-28') for s in due]; summary('17 honest checks on the day itself','2027-01-28')

def s_renewal():
    """a changed source, a new row, new reviews, a question and the owner's new answer"""
    import ast; src=Path(CLOCK).parent/'ends.py'; ns={}; exec(open(src).read(),ns)
    r=[l for l in rd(REG).splitlines() if l.startswith('| S317 |')][0]; main(); sub(REG,r,r.replace('2026-12-29',T)); commit('text')
    old=rd(LOG); ns['renew'](T); new=rd(LOG); rules=sorted({m for m in re.findall(r'(?m)^- Owner approved (\S+) ',new) if f'- Owner approved {m} ' in new and re.search(rf'(?m)^- Withdrawn {T}, .* Owner approved {m} ',new)})
    wr(LOG,old); ask(rules,T); wr(LOG,new); summary(f'changed source, honest renewal of {len(rules)} sets',T); print('   next after it',next_(T))
