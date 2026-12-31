# WORK=FOLDER BRAIN_COMMIT=COMMIT run.py FILE [NAME ...]: run each function s_* of FILE, four at a time, each in its own clone FOLDER/clone0 to clone3
import subprocess,sys,re,os,queue,threading
f=sys.argv[1]; names=re.findall(r'^def (s_\w+)',open(f).read(),re.M)
if len(sys.argv)>2: names=[n for n in names if n in sys.argv[2:]]
q=queue.Queue(); [q.put(n) for n in names]; out={}
def w(i):
    while True:
        try: n=q.get_nowait()
        except queue.Empty: return
        p=subprocess.run([sys.executable,'-B','-c',f"import sys;sys.path.insert(0,{os.path.dirname(os.path.abspath(__file__))!r});ns={{}};exec(open({f!r}).read(),ns);ns['reset']();ns[{n!r}]()"],env={**os.environ,'CL':os.path.join(os.environ['WORK'],f'clone{i}')},capture_output=True,text=True)
        out[n]=p.stdout+p.stderr[-600:]
t=[threading.Thread(target=w,args=(i,)) for i in range(4)]; [x.start() for x in t]; [x.join() for x in t]
for n in names: print(out[n])
