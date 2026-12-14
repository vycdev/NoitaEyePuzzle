"""Join full B signatures for original continuation and every true-gap fill."""
from collections import defaultdict
from common654 import data, cpu, solve, save
from swap654 import join, states, choices
from continuations import canonical
from known654 import apply
from restore654 import all_ranks

def split(h):
    j,t,g,y,sig=h
    outside=sig[6:24]+sig[30:]
    return canonical(outside),canonical(outside+sig[:6]),canonical(outside+sig[24:30]),canonical(outside+sig[:6]+sig[24:30])

def filter_events(p,m,hits,rev):
    signatures={h:split(h) for h in hits}
    def supported(q,query):
        pending=defaultdict(list)
        for h in query: pending[signatures[h][0]].append(h)
        used=set()
        for code,group in states(q,m,rev).items():
            if code not in pending: continue
            for leg in group:
                cache={}
                def values(i,j,t):
                    if (i,j,t) not in cache:
                        word=q['crib'][i][30:]
                        word[j-30]=t
                        out=defaultdict(list)
                        for sig,u,w in choices(m,leg,i,word,rev): out[sig].append((u,w))
                        cache[i,j,t]=out
                    return cache[i,j,t]
                for h in pending[code]:
                    if h in used: continue
                    j,t,g,y,_=h
                    _,first,second,full=signatures[h]
                    for u,l in values(0,j,t).get(first,()):
                        for v,r in values(4,g,y).get(second,()):
                            if any(t in l and l[t]!=x for t,x in r.items()): continue
                            if any(abs(x-w)<=1 for a,x in l.items() for b,w in r.items() if a!=b): continue
                            if canonical(leg[-1]+u+v)==full:
                                used.add(h)
                                break
                        if h in used: break
        return used
    also=supported(p,hits)
    remaining=set(hits)-also
    others={}
    for j in [32,33]:
        query=remaining.copy()
        for t in range(27):
            if not query: break
            if t==p['crib'][7][j]: continue
            alt=solve.change(p,(7,j,t))
            query-=supported(alt,query)
        others[j]=sorted(query)
    return len(also),others

def run():
    start=cpu()
    p,r=data()[8]
    obj={}
    for x in (1,2):
        hits,_=join(p,r,x,False)
        m=r['offers'][2-x]
        a,t=solve.timed(filter_events,p,m,hits,False,limit=30)
        print(x,t,a[0],[len(v) for v in a[1].values()],flush=True)
        b,u=solve.timed(filter_events,p,m,hits,True,limit=30)
        assert a==b
        obj[x]=dict(cpu=[t,u],clean=a[0],left={j:len(v) for j,v in a[1].items()})
        for j,vals in a[1].items():
            if not vals: continue
            h=vals[0]
            q=apply(p,h)
            fits,times=all_ranks(q,r,7,j,h[-1])
            assert {rank for rank,pos,token in fits if pos==j}=={x}
            assert (3-x,65-j,q['crib'][7][j]) in fits
            obj[x].update(support=sorted(fits),timings=times,knownGap=j,hit=[*h[:4],list(h[4])],
                originalKey=fits[x,j,q['crib'][7][j]],rivalKey=fits[3-x,65-j,q['crib'][7][j]])
            break
        save('coverage.json',dict(cpu=cpu()-start,rows=obj))
        if 'hit' in obj[x]: break
if __name__=='__main__': run()
