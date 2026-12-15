"""Synthetic terminal predictions by overlap, conditional on one event withheld."""
from collections import Counter
from itertools import product
from time import process_time,monotonic
import json
import model as M
import practice
import terminal
from decision import process


def incident(m,e,rev,truth):
    # Signed convention, so q=-k[t]. Only the target edge can
    # depend on both changed values.
    g,t=e
    hs=set(range(m))
    qs=set(range(m))
    for (u,v),s in rev.items():
        if (u,v)==e:
            continue
        if u==g:
            hs&={(z+truth[v])%m for z in s}
        elif v==t:
            qs&={(truth[u]-z)%m for z in s}
    allow=rev.get(e,set(range(m)))
    pairs={(h,q) for h in hs for q in qs if (h-q)%m in allow}
    edges=[(u,v,s) for (u,v),s in rev.items() if u==g or v==t]
    assert (truth[g],truth[t]) in pairs
    assert pairs=={(h,q) for h in range(m) for q in range(m)
                   if all(((h if u==g else truth[u])-(q if v==t else truth[v]))%m in s
                          for u,v,s in edges)}
    return pairs


def tiny(proc):
    r=M.rng('depth')
    outcomes=Counter()
    for i in range(400):
        m=i%3+2
        e=(0,2)
        truth=dict(enumerate(r.randrange(m) for j in range(4)))
        rev={(u,v):set(M.D.members(r.randrange(1<<m)))|{(truth[u]-truth[v])%m}
             for u in range(2) for v in (2,3) if (u,v)!=e or r.randrange(2)}
        base={x:M.D.bits(vals) for x,vals in rev.items()}
        rows=[set(r.sample(range(7),m)) for _ in range(m)]
        initial=[((h-q)%m,truth|{0:h,2:q}) for h,q in incident(m,e,rev,truth)]
        restricted=set().union(*(rows[j] for j,z in initial))
        joint,exact,_=terminal.envelope(proc,m,e,base,rev,rev.get(e,set(range(m))),rows,
                                         initial,lambda i,x:None,(1,1),monotonic()+2)
        a,b=set(),set()
        for x in product(range(m),repeat=4):
            if all((x[u]-x[v])%m in ok for (u,v),ok in rev.items()):
                b.update(rows[(x[0]-x[2])%m])
                if x[1]==truth[1] and x[3]==truth[3]:
                    a.update(rows[(x[0]-x[2])%m])
        assert a==restricted and b==joint and exact
        outcomes['same' if a==b else 'more']+=1
    return outcomes


def evaluate(proc,c,packet,reset,H,k,p,deadline,earlier):
    def compare(e,base,rev,choices,rows,truth,verify):
        g,t=e
        init=[]
        known=set()
        for h,q in sorted(incident(30,e,rev,truth)):
            j=(h-q)%30
            if rows[j]-known:
                init.append((j,truth|{g:h,t:q}))
                known.update(rows[j])
        prev=earlier.get({0:'E1',4:'E3'}.get(p,''))
        if prev and prev['complete']:
            for j,sol in init:
                verify(j,sol)
            assert len(known)<=prev['size']
            return dict(reused=True,fixed=len(known),size=prev['size'],complete=True,calls=[])
        limit=100 if prev else 12
        full,exact,calls=terminal.envelope(proc,30,e,base,rev,choices,rows,init,
                                            verify,(limit,limit),deadline)
        assert known<=full
        if prev and exact:
            assert len(full)>=prev['size']
        return dict(reused=False,fixed=len(known),size=len(full),complete=exact,calls=calls)
    return terminal.holdout(proc,c,packet,reset,H,k,p,deadline,project=compare)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    previous=json.loads((M.OUT/'terminal.json').read_text())['cases']
    assert len(previous)==36
    report={'cases':[]}
    with process('anchor') as proc:
        report['tiny']=tiny(proc)
        print(report['tiny'],flush=True)
        for i,row in enumerate(previous):
            c,packet,js,reset,H,k=practice.plant(row['cid'],row['mode'],'anchor')
            order=sorted(range(9),key=M.lengths.__getitem__)
            order=[order[0],order[-1]]+order[1:-1]
            for p in order:
                if monotonic()-w>=1640:
                    break
                out=evaluate(proc,c,packet,reset,H,k,p,w+1640,row)
                reach=sum(n>M.lengths[p] for n in M.lengths)
                report['cases'].append(dict(cid=c.cid,mode=row['mode'],panel=p,others=reach,**out))
                report.update(wall=monotonic()-w,python=process_time()-t)
                M.save('depth',report)
            print(i,round(monotonic()-w,2),len(report['cases']),flush=True)
            if monotonic()-w>=1640:
                break
