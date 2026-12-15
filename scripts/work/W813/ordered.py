"""Larger periods. One cell per stop and frame for the joint R/F rule."""
import subprocess,time,sys,json
from inputs import GEN,OUT,save
from decide import make_data

def run(scope,route,lo,hi,cap,tag):
    t=time.monotonic()
    proc=subprocess.Popen([GEN/'ordered',str(route),str(cap)],text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    cells=[]
    for hdr,data in make_data(scope,route,lo,hi,tag):
        assert data
        proc.stdin.write(data)
        proc.stdin.flush()
        stats=[]
        while True:
            row=proc.stdout.readline().strip()
            if not row:
                code=proc.wait()
                save(tag+scope+str(route),dict(status='UNKNOWN',at=hdr,code=code,cells=cells))
                raise RuntimeError((route,hdr,code))
            if row.startswith('end '):break
            v=list(map(int,row.split()))
            L=v[0]
            assert len(v)==5+3*L and sum(v[-L:])+v[2]==82**L
            stats.append(v)
        sec=float(proc.stdout.readline().split()[1])
        assert len(stats)==hi-lo+1
        cells.append([hdr,stats,sec])
        if len(cells)%6==0 or scope=='eye':
            print(hdr,route,round(sum(x[-1] for x in cells),3),
                  [r[5:5+min(5,r[0])] for r in stats],flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    save(tag+scope+str(route),dict(status='complete',cells=cells,elapsed=time.monotonic()-t,
            fields='L other_anchors leaves fits digest tried[1:L] kept[1:L] cut_words[1:L]'))

def check(scope,tag):
    a,b=[json.loads((OUT/(tag+scope+str(i)+'.json')).read_text()) for i in [0,1]]
    assert a['status']==b['status']=='complete'
    assert len(a['cells'])==len(b['cells'])==(6 if scope=='eye' else 96)
    for x,y in zip(a['cells'],b['cells']):
        assert x[0]==y[0] and len(x[1])==len(y[1])
        for r,t in zip(x[1],y[1]):assert r[0]==t[0] and r[2:]==t[2:]
    for v in [a,b]:
        print('cpu',sum(x[-1] for x in v['cells']),'elapsed',v['elapsed'])
        for j in range(len(v['cells'][0][1])):
            rows=[c[1][j] for c in v['cells']]
            print(rows[0][0],[sum(z) for z in zip(*rows)][1:])
if __name__=='__main__':
    scope,r,tag=sys.argv[1:4]
    if r=='check':check(scope,tag)
    else:run(scope,int(r),*map(int,sys.argv[4:]),tag)
