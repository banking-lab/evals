import sys,datetime,collections,re
from pathlib import Path
root=Path(sys.argv[1]); sys.path.insert(0,str(root/'scripts'))
import research,release
days=sys.argv[2:]
base=None
for d in days:
    a=research.Audit(root,datetime.date.fromisoformat(d))
    if a.errors: print(d,a.errors[:3]); continue
    log=a.log
    st=release.states(a,log)
    full=[r for _,x,_ in release.parts((root/release.NOTE).read_text(),a.defs) for r in x]
    n=sum(st[r][0]=='approved' for r in full)
    rd=a.ready()
    print(d,'release',n,'/',len(full),'sets ready',len(rd),'approved rules total',sum(v[0]=='approved' for v in st.values()))
    if base is None:
        base=set(rd); scope=set().union(*(research.closure([r],a.dependencies) for r in base)) if base else set()
        srcs=set().union(*(a.evidence[r] for r in scope)) if scope else set()
        print(' sources under approved sets',len(srcs), sorted(collections.Counter(getattr(a,'due',{}).get(s,'?')[:10] for s in srcs).items()))
