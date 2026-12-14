"""Descriptive full pair-menu control. Shared head priorities, fixed 66/5/tail."""
import delays as d
from shared import *

def packets():
    msgs=w9.load_wires()
    charts=d.shapes()
    rng=random.Random(733)
    base=deals()
    for r in range(200):
        priority=list(range(74))
        if r:
            rng.shuffle(priority)
        jobs=[]
        for B0 in base.values():
            B=B0.copy()
            free=[i for i in priority if B0[i] not in (66,5)]
            for i,j in zip(sorted(free),free):
                B[i]=B0[j]
            assert B[74:]==B0[74:] and sorted(B)==list(range(83))
            assert all(B.index(c)==B0.index(c) for c in (5,66))
            for rule in w21.YRULES:
                Y=traced(B,rule,[msgs[6],msgs[0]])
                f=next(t for t,x in enumerate(zip(*Y)) if x[0]!=x[1])
                for X,names in charts:
                    jobs.append((82,X,[y[:64] for y in Y],f))
        yield jobs

if __name__=='__main__':
    start=limit()
    counts=[]
    replay=[]
    for r,jobs in enumerate(packets()):
        if d.timed_children()+time.process_time()>1470: break
        raw='\n'.join(d.encode_job(*q) for q in jobs)+'\n'
        stats=[]
        for alg in ('AB' if r<4 else 'A'):
            import subprocess
            run=subprocess.run([TMP/'delays',alg],text=True,input=raw,capture_output=True,check=True)
            out=[]
            for job,line in zip(jobs,run.stdout.splitlines(),strict=True):
                arr=list(map(int,line.split()))
                L=63-job[-1]
                assert sum(arr[:65])==1+81*L+81**2*L*(L-1)//2
                assert len(arr[132:])==4*arr[64]
                out.append((arr[:130],arr[132:]))
            if stats:
                assert stats==out
                replay.append(r)
            stats=out
        counts.append(sum(v[0][64] for v in stats))
        assert counts[0]==1
        if r%10==0: print('packet',r,'CPU',round(d.timed_children(),3),'hits',sum(counts),flush=True)
    save('randomheads',dict(seed=733,observed=counts[0],null_counts=counts[1:],replay=replay,
        child_cpu_s=round(d.timed_children(),5),rank=sum(k>=counts[0] for k in counts),denom=len(counts)),start)
