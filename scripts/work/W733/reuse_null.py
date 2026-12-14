"""Descriptive reuse control with 60 charts packed into one integer."""
import itertools
import subprocess
from shared import *
import delays

def table(charts,m):
    support=[]
    stable=0
    for i,X in enumerate(charts):
        support.append({(x-y)%m for x in X for y in X})
        if {(x+m//2)%m for x in X}==set(X):stable|=1<<i
    flags=[sum(1<<j for j,D in enumerate(support) if v in D) for v in range(m)]
    return ' '.join(map(str,[m,m//2,stable,*flags]))+'\n',support,stable

def queries(ys):
    return str(len(ys))+'\n'+''.join(str(len(y))+' '+' '.join(map(str,y))+'\n' for y in ys)

def probe(y,allowed,stable,m):
    hits=0
    seen=set()
    for i,a,j,b in delays.enumerate_lags(len(y)-1,m):
        d=[]
        for t,v in enumerate(y):
            d.append((v-(a*d[t-i] if i and i<=t else 0)-(b*d[t-j] if j and j<=t else 0))%m)
        for k,poss in enumerate(allowed):
            if set(d)<=poss:
                hits+=1
                p=m//2 if stable&(1<<k) else m
                seen.add((k,tuple((lag,q%p) for lag,q in ((i,a),(j,b)) if q%p)))
    return hits,len(seen)

exe=TMP/'reuse_null'
def controls():
    m=6
    charts=[[v for v in range(m) if z>>v&1] for z in range(1,64)]
    config,supp,stable=table(charts,m)
    rng=random.Random(733)
    ys=[(i,*row) for i in range(1,6) for row in itertools.product(range(m),repeat=2)]
    ys.extend([[rng.randrange(1,m)]+[rng.randrange(m) for _ in range(13)] for _ in range(8)])
    run=subprocess.run([exe],text=True,input=config+queries(ys),capture_output=True,check=True)
    parsed=list(map(int,run.stdout.split()[:-1]))
    assert len(parsed)==2*len(ys)
    for i,y in enumerate(ys):
        assert tuple(parsed[2*i:2*i+2])==probe(y,supp,stable,m)
    return len(ys)

def run():
    start=limit()
    n=controls()
    print('controls',n,flush=True)
    shapes=delays.shapes()
    config,supp,stable=table([s for s,_ in shapes],82)
    assert stable.bit_count()==20
    # Match the complete-delay programs on the planted long-lag cases.
    q=delays.synthetic()[-4:]
    planted=[[(u-v)%82 for u,v in zip(Y[0],Y[1])] for m,X,Y,f in q]
    exhaustive=[(82,X,[y,[0]*len(y)],0) for y in planted for X,_ in shapes]
    oracle,cpu=delays.run(exhaustive)
    def counts(rows):
        nominal=distinct=0
        for k,good in enumerate(rows):
            p=41 if stable>>k&1 else 82
            nominal+=len(good)
            distinct+=len({tuple((i,a%p) for i,a in ((r[0],r[1]),(r[2],r[3])) if a%p) for r in good})
        return nominal,distinct
    expected=[counts([row[2] for row in oracle[i*60:(i+1)*60]]) for i in range(4)]
    sample=subprocess.run([exe],text=True,input=config+queries(planted),capture_output=True,check=True)
    assert list(map(int,sample.stdout.split()[:-1]))==[v for pair in expected for v in pair]
    observed=json.loads((OUT/'reuse.json').read_text())
    reference=[]
    for trials in observed['per_pair'].values():
        for trial in trials.values():
            bychart=dict(trial['passing'])
            reference.append(counts([bychart.get(i,[]) for i in range(60)]))
    rows=[]
    # Fresh reset of the same priority order as randomheads.packets().
    rng=random.Random(733)
    base=deals()
    M=w9.load_wires()
    with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        proc.stdin.write(config)
        for rep in range(100):
            priority=list(range(74))
            if rep:rng.shuffle(priority)
            Yall=[]
            for B0 in base.values():
                B=B0.copy()
                free=[i for i in priority if B0[i] not in (5,66)]
                for i,j in zip(sorted(free),free):B[i]=B0[j]
                assert B[74:]==B0[74:] and all(B0.index(x)==B.index(x) for x in (5,66))
                for rule in w21.YRULES:
                    Yall.append(traced(B,rule,M))
            qs=[]
            for i,j in itertools.combinations(range(9),2):
                for Y in Yall:
                    dy=[(a-b)%82 for a,b in zip(Y[i],Y[j])]
                    f=next(k for k,u in enumerate(dy) if u)
                    qs.append(dy[f:])
            proc.stdin.write(queries(qs));proc.stdin.flush()
            resp=proc.stdout.readline().split()
            cpu_s=float(resp[-1])
            ans=np.asarray(resp[:-1],dtype=np.int64).reshape(36,12,2)
            if rep==0:assert ans.reshape(-1,2).tolist()==[list(v) for v in reference]
            per=ans.sum(axis=1)
            rows.append([int(np.count_nonzero(per[:,0])),*per.max(axis=0).tolist()])
            if rep%10==0: print(rep,rows[-1],cpu_s,flush=True)
            if cpu_s>=1400 or cpu_s+time.process_time()>1460:break
        proc.stdin.close()
        assert proc.wait()==0
    ranks=(np.asarray(rows)>=rows[0]).sum(axis=0).tolist()
    ranks[0]=sum(v[0]>0 for v in rows)
    save('reuse_null',dict(tiny=n,plants=expected,oracle_cpu=cpu,seed=733,rows=rows,denom=len(rows),
                           ranks=ranks,native_cpu_s=cpu_s),start)

if __name__=='__main__':run()
