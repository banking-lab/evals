from lib import *
D='2027-01-28';T='2027-01-25'
due="S064 S204 S225 S226 S230 S253 S315 S316 S317 S318 S319 S332 S335 S340 S356 S371".split()
def s_control(): report('control: unrelated change')
def s_honest16():
    [recheck(s,'2027-01-27') for s in due]; report('16 honest rechecks',D); print([ (d,approved(d)) for d in('2027-02-26','2027-02-27')])
def s_empty16(): [recheck(s,D,who='x',cmp='x',find='x') for s in due]; report('16 empty rechecks x x x',D)
def s_changed(): recheck('S317','2027-01-27','changed'); report('changed, right revision','2027-01-27')
def s_changedwrong(): recheck('S317','2027-01-27','changed',rev='a'*64); report('changed, wrong revision','2027-01-27')
def s_unchwrong():
    recheck('S317','2027-01-27','unchanged',rev='a'*64); report('unchanged, wrong revision','2027-01-27'); print(research('2027-01-27')[1][-420:])
def s_caps(): recheck('S317','2027-01-27','Changed'); report('Changed with capital','2027-01-27')
def main():
    recheck('S317','2027-01-20','changed'); commit('m'); reset(git('rev-parse','HEAD').strip())
    return [l for l in rd(RC).splitlines() if l.startswith('| S317')][0],[l for l in rd(REG).splitlines() if l.startswith('| S317 |')][0]
def s_drop(): r,_=main(); sub(RC,r+'\n',''); report('main changed: row dropped',T)
def s_tounch(): main(); sub(RC,'| changed |','| unchanged |'); report('main changed: set to unchanged',T)
def s_towith(): main(); sub(RC,'| changed |','| withdrawn |'); report('main changed: set to withdrawn, finding untouched',T)
def s_day(): main(); sub(RC,'S317 2027-01-20','S317 2027-01-19'); report('main changed: day edited',T)
def s_later(): main(); recheck('S317','2027-01-24'); report('main changed: later unchanged look',T)
def s_del(): main(); (R/RC).unlink(); report('main changed: table deleted',T)
def s_rev(): main(); sub(RC,revs('S317'),'b'*64); report('main changed: revision spoiled',T)
def s_date(): _,r=main(); sub(REG,r,r.replace('2026-12-29','2027-01-25')); report('main changed: only date of source row renewed',T)
def s_sameday():
    # row itself dated the day of the changed record
    r=[l for l in rd(REG).splitlines() if l.startswith('| S317 |')][0]
    recheck('S317','2026-12-29','changed'); commit('m'); reset(git('rev-parse','HEAD').strip()); print('main',approved())
    sub(RC,revs('S317'),'b'*64); report('main changed on the day of the row: revision spoiled')
def s_days():
    import research as rs,datetime
    a=rs.Audit(R,datetime.date(2026,12,31)); need=set().union(*(a.evidence[x] for r in a.ready() for x in rs.closure([r],a.dependencies)))
    one=[s for s in need if a.due[s].startswith('2027-01-29')]
    [recheck(s,'2027-01-27') for s in due]; print('### 16 rechecked:',[(d,approved(d)) for d in ('2027-01-28','2027-01-29')])
    [recheck(s,'2027-01-27') for s in one]; print('with',one,':',[(d,approved(d)) for d in ('2027-01-28','2027-01-29','2027-02-25','2027-02-26')])
