from pathlib import Path
import lib
exec((Path(lib.CLOCK).parents[2]/'2026-12-31-brain-pr-269/tries/fixes.py').read_text())
def approve(r,v,review=True):
    t=rd(LOG); i=t.index('\n## ')+1
    wr(LOG,t[:i]+f'## 2026-12-31 — A made up entry\n\nNothing was decided.\n\n'+(f'- Independent review passed {r} {v}\n' if review else '')+f'- Owner approved {r} {v}\n\n'+t[i:])
def value(r):
    return sh(sys.executable,'-B','-c',"import sys,datetime,pathlib;sys.path.insert(0,'scripts');import research;print(research.Audit(pathlib.Path('.').resolve(),datetime.date.today()).attested(sys.argv[1]))",r).stdout.strip()
NOTE='05-Specifications/Account-Change-Basics.md'
def edit():
    t=rd(NOTE); i=t.index('\n\n')+2; wr(NOTE,t[:i]+'A made up limit of the rules below.\n\n'+t[i:])
def s_no_review(): ask(['ACC-28']); approve('ACC-28',value('ACC-28'),False); summary('approval that nobody gave, without a review line')
def s_later_text():
    """an approval of a text that the branch held for one commit, merged before the text itself"""
    old=rd(NOTE); edit(); commit('text'); ask(['ACC-28']); v=value('ACC-28'); wr(NOTE,old); approve('ACC-28',v); summary('approval of a text that is taken back in the same change',None,'ACC-28')
    reset(git('rev-parse','HEAD').strip()); edit(); summary('  then the text comes back',None,'ACC-28')
