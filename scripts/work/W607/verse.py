from trial import src,rng,OUT,ABC,parse
from audit import book
from collections import Counter
import json,time,subprocess
from itertools import accumulate
from pathlib import Path
from bisect import bisect_left

def analyze(Y,caps):
    out=[]
    for mask in range(1,512):
        js=[j for j in range(9) if mask>>j&1]
        f=Counter(x for j in js for x in Y[j])
        by=sorted(f[x] for x in range(83))
        rows=[caps[len(Y[j])] for j in js]
        upper=[sum(col) for col in zip(*rows)]
        prefix=list(accumulate(by,initial=0))
        data=[]
        for m in range(1,5):
            best,k=max((prefix[m*k]-upper[k-1],k) for k in range(1,21))
            # Independent order-statistic threshold dual for least mass.
            v=max(m*k*h-sum(max(0,h-t) for t in by) for h in set(by))
            assert v==prefix[m*k]
            data.append([best,k,v,upper[k-1]])
        out.append(data)
    return out

def plant(i):
    g=rng('verse',i)
    labels=g.sample(range(83),83)
    Y=[]
    for n in src.lens:
        run=g.choice(runs)
        size=g.randint(1,n)
        p=g.randrange(len(run)-size+1)
        seq=[labels[4*x+g.randrange(4)] for x in run[p:p+size]]
        seq+=g.choices(labels[80:],k=n-size)
        g.shuffle(seq)
        Y.append(seq)
    return Y

if __name__=='__main__':
    tic=time.perf_counter()
    texts=dict(src.books())['FI']
    assert texts==[''.join(filter(str.isalpha,t)) for t in book(False)]
    hist=Counter(''.join(texts))
    order=''.join(sorted(ABC,key=lambda c:(hist[c],c)))
    runs=[[order.index(c) for c in t] for t in texts]
    packet=[' '.join(map(str,[len(run)]+run)) for run in runs]
    def call(items):
        s='\n'.join(packet+[' '.join(map(str,w)) for w in items])+'\n'
        r=subprocess.check_output([Path('generated/work_W607/verse')],input=s,text=True)
        return [list(map(int,l.split())) for l in r.splitlines()]
    caps={}
    trials={}
    for n,line in zip(src.lens,call([[0,n] for n in src.lens])):
        trials[n]=line[0]
        caps[n]=line[5:]
        assert line[0]==sum(len(row)-n+1 for row in runs) and caps[n][-1]==n
    for i in range(1,25):
        Y=plant(i)
        assert all(w[3][0]<=0 for w in analyze(Y,caps))
    _,Y=src.eyes()
    out=analyze(Y,caps)
    summary={}
    for m in range(4):
        summary[m+1]=[sum(v[m][0]>0 for i,v in enumerate(out,1) if bin(i).count('1')==j)
                      for j in range(1,10)]
    print(order,min(map(len,runs)),out[-1],summary,flush=True)
    fixed={}
    for a in 'AB':
        targets=[]
        for y in Y:
            t=parse(y,a+'C')[0]
            c=[t.count(l) for l in order]
            targets.append([1,sum(c)]+c)
        fixed[a]=[]
        for target,line in zip(targets,call(targets)):
            _,n,*counts=target
            total,d,j,p,ties,*winner=line
            assert total==sum(len(run)-n+1 for run in runs)
            assert [runs[j-1][p:p+n].count(x) for x in range(20)]==winner
            assert sum(max(0,r-s) for r,s in zip(counts,winner))==d
            fixed[a].append(dict(n=n,total=total,d=d,runo=j,start=p,ties=ties,
                                 target=counts,nearest=winner))
        print(a,[v['d'] for v in fixed[a]],sum(v['d'] for v in fixed[a]))
    (OUT/'verse.json').write_text(json.dumps(dict(order=order,caps=caps,trials=trials,subsets=out,
                     failures_by_size=summary,fixed=fixed)))
    print(time.perf_counter()-tic)
