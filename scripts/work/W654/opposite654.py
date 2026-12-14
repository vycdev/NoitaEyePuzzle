"""Refine the orbit join to rows that each force a different offer."""
from collections import Counter
from functools import lru_cache
from interval654 import domain, generate
from common654 import data, cpu, solve, save, replace
from continuations import canonical
from double654 import refit
from audit654 import read
from sat654 import insertions, one
from continuations import packet

def pooled(fn):
    @lru_cache(maxsize=32)
    def lookup(w): return fn(w)
    def get(w):
        codes={}
        return lookup(tuple(t if t<22 or t==26 else codes.setdefault(t,22+len(codes)) for t in w))
    return get

def assess(p,r,x,fixed,rev):
    q=solve.change(p,(5,33,1))
    allowed,A,B=domain(q,r,x,rev)
    A,B=pooled(A),pooled(B)
    base=q['crib'][0][30:]
    prev=q['crib'][0][29]
    counts=Counter()
    trials=sorted(set(generate(base,prev,allowed,fixed)),key=lambda a:(len(set(a[2]+a[3])&{22,23,24,25}),a))
    counts['trials']=len(trials)
    best=None
    for j,g,u,v in trials:
        joint=A(u)&B(v)
        if not joint: continue
        counts['overlap']+=len(joint)
        joint-=A(v)
        joint-=B(u)
        if not joint: continue
        counts['opposite']+=len(joint)
        for t in range(27):
            joint-=B(u[:j]+(t,)+u[j+1:])
            if not joint: break
        if not joint: continue
        counts['knownMove']+=len(joint)
        clean=set(joint)
        for t in range(27):
            if t!=u[j]: clean-=A(u[:j]+(t,)+u[j+1:])
            if not clean: break
        counts['knownText']+=len(clean)
        both=set(clean)
        if both:
            for t in range(27):
                if t!=v[g]: both-=B(v[:g]+(t,)+v[g+1:])
                both-=A(v[:g]+(t,)+v[g+1:])
                if not both: break
        counts['bothKnownText']+=len(both)
        code,vals=min(both or clean or joint)
        sig=canonical(vals+code)
        item=(not both,not clean,u,v,j,g,sig)
        if best is None or item<best: best=item
    if best is None: return counts,None
    _,_,u,v,j,g,sig=best
    h=replace(q,0,q['crib'][0][:30]+list(u))
    clean,fits=refit(h,r,sig,j+30)
    assert clean==[x] and {v for v,pos,t in fits if pos==30+j}=={x}
    assert (x,g+30,v[g]) not in fits
    return counts,dict(sig=list(sig),source=x,other=3-x,trueGap=30+j,gap=30+g,token=v[g],
                before=u,after=v,clean=clean,support=sorted(fits),keyA=fits[x,j+30,u[j]],keyB=fits[3-x,g+30,v[g]])

def confirm(p,r,w):
    q=packet(solve.change(p,(5,33,1)),w['sig'])
    q=replace(q,0,q['crib'][0][:30]+list(w['before']))
    g=w['trueGap']-30
    short=tuple(w['before'][:g])+tuple(w['before'][g+1:])
    trials=list(insertions(short))
    choices=set(z for j,t,z in trials)
    hits=[]
    times=[]
    for x,m in enumerate(r['offers'],1):
        words,u=solve.timed(one,q,m,0,choices,limit=30)
        hits.extend((x,j,t) for j,t,z in trials if z in words)
        times.append(u)
    assert sorted(hits)==sorted(map(tuple,w['support']))
    return times

def run():
    start=cpu()
    p,r=data()[6]
    obj={}
    k=next(iter(read('interval')['runs'].values()))['witness']
    check=confirm(p,r,k)
    for fixed in [True,False]:
        for x in (1,2):
            try:
                a,t=solve.timed(assess,p,r,x,fixed,False,limit=30)
                print(x,fixed,a[0],bool(a[1]),t,flush=True)
                b,u=solve.timed(assess,p,r,x,fixed,True,limit=30)
                assert a==b
                obj[str((fixed,x))]=dict(cpu=[t,u],stats=a[0],witness=a[1],sat=confirm(p,r,a[1]) if a[1] else None)
            except TimeoutError:
                print('UNKNOWN',fixed,x,flush=True)
                obj[str((fixed,x))]=dict(status='UNKNOWN',witness=None)
            save('opposite.json',dict(cpu=cpu()-start,intervalSAT=check,runs=obj))
        if any(z.get('stats',{}).get('knownText') for z in obj.values()): break
if __name__=='__main__': run()
