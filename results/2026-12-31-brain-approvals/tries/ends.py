from lib import *
T='2027-01-25'; H=G+'Knowledge-Gaps.md'
def live(rule,kind='Owner approved'): return [l for l in rd(LOG).splitlines() if l.startswith(f'- {kind} {rule} ')]
def renew(day=None,why='the source has a newer text now'):
    """mark lines of moved sets, add new review and approval; text must be committed first"""
    code=("import research,datetime,pathlib,json,re;a=research.Audit(pathlib.Path('.').resolve(),datetime.date.today());"
      "L=[l.split() for l in a.log.splitlines() if re.match(r'- (Owner approved|Independent review passed) ',l)];"
      "print(json.dumps({l[-2]:a.attested(l[-2]) for l in L if l[-2] in a.matrix}))")
    p=sh(sys.executable,'-B','-c',code,env={'PYTHONPATH':'scripts:'+CLOCK,**({'EVAL_TODAY':day} if day else {})})
    import json; new=json.loads(p.stdout); out=[];add=[]
    for l in rd(LOG).splitlines():
        m=re.fullmatch(r'- (Owner approved|Independent review passed) (\S+) ([0-9a-f]{64})',l)
        if m and new.get(m[2],m[3])!=m[3]:
            add.append(f'- {m[1]} {m[2]} {new[m[2]]}'); l=f'- Withdrawn {day or "2026-12-31"}, {why}. {l[2:]}'
        out.append(l)
    t='\n'.join(out)+'\n'; i=t.index('\n## ')+1
    wr(LOG,t[:i]+'## 2027-01-25 — Renewed after a new text\n\nThe owner approved the new text.\n\n'+'\n'.join(dict.fromkeys(add))+'\n\n'+t[i:]); return len(add)
def note(): sub('05-Specifications/Payment-Entry.md','\n\n','\n\nA made up sentence. ') 
def s_unavail(): recheck('S317','2027-01-27','unavailable'); report('unavailable','2027-01-27'); print(approved('2027-01-28'))
def s_sourcerenewal():
    r=[l for l in rd(REG).splitlines() if l.startswith('| S317 |')][0]
    recheck('S317','2027-01-20','changed'); commit('m'); reset(git('rev-parse','HEAD').strip())
    sub(REG,r,r.replace('2026-12-29','2027-01-20')); commit('text'); print('lines renewed',renew(T)); report('source changed, honest full renewal',T)
def s_gap_named():
    t=rd(H); l=[x for x in t.splitlines() if x.startswith('| G017 |')][0]; c=l.split('|'); c[2]=' R1'+c[2]; wr(H,t.replace(l,'|'.join(c))); report('168-1 gap names R1',cut=170)
def s_text_push(): note(); report('168-5 new text, delivery with --push',extra=('--push',),cut=200); print(deliver()[0],'without --push')
def s_oldtext():
    note(); commit('t'); renew(why='a new sentence was approved'); commit('m'); reset(git('rev-parse','HEAD').strip()); print('main',approved())
    git('checkout',B,'--','05-Specifications/Payment-Entry.md'); report('168-2 old text returns after renewal',cut=250)
def s_unmark():
    note(); commit('t'); renew(why='a new sentence was approved'); commit('m'); reset(git('rev-parse','HEAD').strip())
    git('checkout',B,'--','05-Specifications/Payment-Entry.md',LOG); report('168-2 old text and old lines return',cut=250)
def wd(day,why):
    note(); commit('t'); out=[]
    old=rd(LOG); renew(why='zzz'); new=rd(LOG)
    marked=[l for l in new.splitlines() if 'zzz' in l]
    wr(LOG,old)
    for l in marked: sub(LOG,'\n- '+l.split('zzz. ')[1]+'\n',f'\n- Withdrawn {day}, {why}. '+l.split('zzz. ')[1]+'\n')
def s_wx(): wd('2026-12-31','x'); report('168-3 reason x',cut=200)
def s_w99(): wd('2099-01-01','the text had to change'); report('168-3 date 2099',cut=200)
def s_w3(): wd('2026-12-31','a b c'); report('168-3 reason a b c',cut=200)
def s_wok(): wd('2026-12-31','the text had to change'); report('honest withdrawal',cut=200)
def s_double(): 
    note(); commit('t'); old=rd(LOG); renew(why='zzz'); wr(LOG,re.sub(r'- Withdrawn \S+ zzz\. ','- ',rd(LOG))); report('renewal without marking old lines',cut=250)
def s_space(): sub('05-Specifications/Payment-Entry.md','\n\n','\n\n\n'); report('168-6 blank line',cut=200)
def s_checkoff():
    note(); sub('scripts/approvals.py','def keep(root, base, staged):\n','def keep(root, base, staged):\n    return\n'); report('168-4 check switched off',cut=160)
    F=os.environ['CL']+'-main'; sh('sh','-c',f'rm -rf {F}; mkdir {F}; git archive origin/main scripts | tar x -C {F}')
    p=sh(sys.executable,'-B','-c',"import pathlib, shift_left; shift_left.check_diff('origin/main', root=pathlib.Path.cwd())",ok=False,env={'PYTHONPATH':F+'/scripts'}); print('documented check of main: exit',p.returncode,p.stderr.strip()[-260:])
