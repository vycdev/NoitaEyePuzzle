"""Can changing only h stay inside the exact development source?"""
from collections import defaultdict, Counter
import itertools,time
from openscan import data
from draws import *


def conflicts(rows):
    by=defaultdict(list)
    for t,b,j,i,h in rows:
        by[t].append((b,j,i,h))
    return {t:sorted(l) for t,l in by.items() if len({v[-1] for v in l})>1}


def groups(tags,n):
    return conflicts((s[i+1:i+n],b,j,i,s[i]) for b,j,s in tags for i in range(len(s)-n+1))


def schedule(songs,opts,heads):
    na,nb,ha,hb=heads
    calls=0
    chosen=[]
    def visit():
        nonlocal calls
        calls+=1
        if calls>10**6:
            raise TimeoutError
        if len(chosen)==9:
            left=[[ha]+list(t) for t,x,y in chosen]
            right=[[hb]+list(t) for t,x,y in chosen]
            legal=[]
            for pair in running.PAIRS:
                wire=emit(left,(*pair,ha))
                assert wire==audit.forward(right,(*pair,hb))
                if samples.full(wire):
                    legal.append(pair)
            if legal:
                return dict(key=legal[0],support=len(legal),starts=[(x,y) for t,x,y in chosen])
            return None
        n=LENGTHS[len(chosen)]
        for t,x,y in opts[n][heads]:
            if any(j==u and max(i,r)<min(i+n,r+len(v)+1)
                   for v,l,h in chosen for (_,j,i,_),(_,u,r,_) in [(x,l),(y,h)]):
                continue
            chosen.append((t,x,y))
            answer=visit()
            chosen.pop()
            if answer is not None:
                return answer
    try:
        witness=visit()
    except TimeoutError:
        witness='cap'
    return dict(calls=calls,witness=witness)


def main():
    start=time.process_time()
    tags=data()
    books=samples.load_books()
    cases=generate(books,'development',False)
    songs={(i,j):s for i,j,s in tags}
    # Sorted index truncated one past the longest requested suffix.
    limit=136
    def order():
        return sorted((s[t+1:t+1+limit],b,j,t,s[t]) for b,j,s in tags for t in range(len(s)-1))
    while True:
        index=order()
        best=0
        for (u,*l),(v,*r) in zip(index,index[1:]):
            if l[-1]==r[-1] or len(u)<=best or len(v)<=best or u[:best]!=v[:best]:
                continue
            length=next((k for k,(x,y) in enumerate(zip(u,v)) if x!=y),min(len(u),len(v)))
            if length>best:
                best=length
                example=(l,r)
        if best<limit:
            break
        limit*=2
    assert groups(tags,best+1) and not groups(tags,best+2)
    opts={}
    summary=[]
    allowed=[set(range(29)) for _ in cases]
    for k,n in enumerate(LENGTHS):
        collisions=groups(tags,n)
        replay={}
        def key(x):
            return x[0][:n-1]
        for t,group in itertools.groupby(index,key):
            if len(t)<n-1:
                continue
            l=[v[1:] for v in group]
            if any(x[3]!=l[0][3] for x in l):
                replay[t]=sorted(l)
        assert replay==collisions
        pairs=opts[n]=defaultdict(list)
        for t,entries in collisions.items():
            for x,y in itertools.combinations(entries,2):
                if x[-1]==y[-1]:
                    continue
                if (y[0],y[-1])<(x[0],x[-1]):
                    x,y=y,x
                pairs[x[0],y[0],x[-1],y[-1]].append((t,x,y))
        for i,c in enumerate(cases):
            t=bytes(c['plain'][k][1:])
            allowed[i]&={e[-1] for e in collisions.get(t,[])}|{c['key'][2]}
        summary.append(dict(n=n,groups=len(collisions),starts=sum(map(len,collisions.values())),
                            possible_pairs=len(pairs),within=sum(x==y for x,y,_,_ in pairs)))
    common=set.intersection(*(set(g) for g in opts.values()))
    report=[(pair,schedule(songs,opts,pair)) for pair in sorted(common)]
    print(best,summary,allowed,len(report))
    write(OUT/'initials.json',dict(cpu=time.process_time()-start,longest=best,example=example,
              counts=summary,parents=[sorted(v) for v in allowed],schedules=report))


if __name__=='__main__':
    main()
