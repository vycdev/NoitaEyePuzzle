"""When a whole interval has private ranks, all its shuffles stay inside it."""
import resource
from itertools import product
from trial663 import Counter, detail, inputs, gaps, math, time, save, OUT, json, old, w
from exact663 import distribution
from population663 import count
from power663 import oracle, bin_tail


def block(s):
    # Minimal rank-closed interval covering all occurrences of repeated arcs.
    starts=[i for a,b,pos in detail(s) for i in pos]
    a,b=min(starts),max(starts)+2
    while True:
        ranks=set(s[a:b])
        indices=[i for i,u in enumerate(s) if u in ranks]
        lo,hi=indices[0],indices[-1]+1
        if (lo,hi)==(a,b):break
        a,b=lo,hi
    inner=s[a:b]
    outer=s[:a]+(s[a],)+s[b:]
    assert not detail(outer)
    assert count(inner)*count(outer)==count(s)
    return inner,outer


def audit():
    proper=total=0
    for s in product(range(3),repeat=9):
        if not all(a!=b for a,b in zip(s,s[1:])) or not detail(s):continue
        for seq in (s,(3,4)+s+(4,5)):
            inner,outer=block(seq)
            paths=set()
            for u in old.exact(outer):
                j=u.index(inner[0])
                for v in old.exact(inner):
                    path=u[:j]+v+u[j+1:]
                    assert gaps(v)==gaps(path)
                    paths.add(path)
            assert paths==set(old.exact(seq))
            total+=1
            proper+=len(inner)<len(seq)
    return dict(total=total,proper=proper)


def orders(s):
    # Consume one of the different live exit types. The factors for
    # permuting parallel copies are constant, so skip identical subtrees.
    out=[Counter() for _ in range(83)]
    for u,v in zip(s,s[1:]):out[u][v]+=1
    hist=Counter()
    def visit(u,n,open_set,t):
        if not n:
            assert u==s[-1] and not open_set
            hist[t]+=1
            return
        for v in out[u]:
            if out[u][v]:
                out[u][v]-=1
                active=open_set
                if out[u][v]:active=active|{(u,v)}
                elif (u,v) in active:active=active-{(u,v)}
                visit(v,n-1,active,t+len(active))
                out[u][v]+=1
    visit(s[0],len(s)-1,set(),0)
    return hist


def solve(s):
    inner,outer=block(s)
    ni,no=count(inner),count(outer)
    if ni<=100000:
        h=Counter(gaps(t) for t in w.support.trails(inner))
        method='traversal'
    else:
        try:
            h,n=distribution(inner,ni)
            method='cuts'
        except OverflowError:
            h=orders(inner)
            method='orders'
    assert sum(h.values())==ni and gaps(s) in h
    return dict(n=len(s),length=len(inner),size=ni*no,inside=ni,outside=no,
                method=method,top=max(h),mass=no*h[max(h)],hist=sorted(h.items()))


def main():
    resource.setrlimit(resource.RLIMIT_CPU,(380,380))
    start=time.monotonic()
    t0=time.process_time()
    checks=audit()
    print(checks,flush=True)
    _,draw,_=inputs()
    prev=json.loads((OUT/'rigid.json').read_text())
    rows=[]
    avg=prev['low']
    exact=prev['exact_low']
    for i in prev['unresolved']:
        # P stores the completed companion maxima. Only the capped
        # component of each packet requires a new census.
        prior=next(r['spans'] for r in prev['rows'] if r['i']==i)
        data={}
        for j,s in enumerate(draw('incidence',i)):
            if not detail(s):continue
            r=prior[str(j)]
            assert count(s)==r['total']
            if r['mass'] is None:
                data[j]=solve(s)
            else:
                data[j]=dict(method='P',length=len(s),top=r['top'],mass=r['mass'],size=r['total'])
        assert sum(t['method']!='P' for t in data.values())==1
        num=math.prod(t['mass'] for t in data.values())
        den=math.prod(t['size'] for t in data.values())
        avg+=oracle(num/den)/19999
        exact+=(20*num<=den)/19999
        rows.append(dict(i=i,spans=data))
        print(i,[(t['length'],t['method'],t['top'],t['mass']) for t in data.values()],
              time.process_time()-t0,flush=True)
    assert prev['low']<=avg<=prev['high']+1e-10
    upper=avg+math.sqrt(math.log(100)/(2*19999))
    result=dict(audit=checks,avg=avg,exact=exact,upper=upper,tail=bin_tail(upper),
                cpu=time.process_time()-t0,seconds=time.monotonic()-start)
    save('blocks',dict(**result,rows=rows))
    print(result)


if __name__=='__main__':main()
