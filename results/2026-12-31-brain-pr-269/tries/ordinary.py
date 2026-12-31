from lib import *
def s_ordinary():
    """Decisions about something else. None should reopen the checks of G002."""
    import research as rs,datetime
    a=rs.Audit(R,datetime.date.today()); base=a.blockers.work_revision('G002'); L=a.log; print('### ordinary decisions')
    for e in ['The owner starts the daily run of the bank at 08:00.','The owner allows the bank to pause the payment run on a holiday.','This approval permits no run.','The rules forbid any run of the builder before the approval.','A bank stops the last run of the day at 18:00.','The owner closed gap 20.','The bank limits the evening run to local payments.']:
        i=L.index('\n## ')+1; wr(LOG,L[:i]+'## 2026-12-31 — Made up\n\n'+e+'\n\n'+L[i:])
        print('reopens' if rs.Audit(R,datetime.date.today()).blockers.work_revision('G002')!=base else 'silent ',e)
