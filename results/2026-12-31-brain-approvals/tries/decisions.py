from lib import *
def s_lapse_silent():
    record(); commit('c'); c,o=deliver('2027-01-28'); print('### unrelated change on 28 January: exit',c,repr(o[:300]),approved('2027-01-28'),research('2027-01-28')[1][-130:])
def s_decided():
    import research as rs,datetime
    a=rs.Audit(R,datetime.date.today()); b=a.blockers; base=b.work_revision('G002'); L=a.log
    def t(e):
        i=L.index('\n## ')+1; wr(LOG,L[:i]+'## 2026-12-31 — '+e+'\n\n'+L[i:])
        x=rs.Audit(R,datetime.date.today()); return x.blockers.work_revision('G002')!=base, x.errors[:1]
    print('plans',list(b.plans['G002']),'questions',list(b.investigations.questions['G002']))
    for e in ['Colour\n\nThe owner chose blue for the page.',
      'Approval\n\n- Owner approved ACC-28 '+'c'*64,
      'Runs stop\n\nThe owner stops every run until further notice.',
      'Work on the refund limit\n\nThe owner allows us to try the refund limit against a real bank.',
      'Refund question\n\nThe owner forbids any attempt against a live service.',
      'Gap 2\n\nThe owner settled gap 2 today.',
      'Gap\n\nThe owner permits a run for G002.',
      'Test\n\nThe owner allows tests for the open refund question.',
      'Dry run\n\nThe owner allows a dry run with the built bank.',
      'Trials\n\nThe owner permits trials.',
      'POC\n\nThe owner permits a proof of concept with the vendor.',
      'Withdrawal\n\n- Withdrawn 2026-12-31, the refund limit was wrong for G002. Owner approved ACC-28 '+'c'*64]:
        print('reopens' if t(e)[0] else 'silent ',t(e)[1],e.replace('\n',' ')[:110])
