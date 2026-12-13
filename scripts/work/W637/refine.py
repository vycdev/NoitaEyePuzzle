"""Refinement necessary conditions. Positions with None are unconstrained."""
from replay import windows,read,source,OUT
import time,json,itertools
from collections import defaultdict

def indexed(s,x):
    seen=defaultdict(set)
    for c,v in zip(s,x):
        if c:seen[v].add(c)
    return all(len(g)==1 for g in seen.values())

def direct(s,x):
    return not any(c and d and c!=d and v==u for j,(c,v) in enumerate(zip(s,x))
                   for d,u in zip(s[:j],x[:j]))

def solve(w,arm,rows):
    s,t=[[c if not word.startswith('SILM') or arm=='full' else None for word in group
          if arm!='delete' or not word.startswith('SILM') for c in word] for group in w]
    masks=[[not v.startswith('SILM') for v in group if arm!='delete' or not v.startswith('SILM')
            for _ in v] for group in w]
    X,Y=[windows(rows,len(v)) for v in (s,t)]
    def select(v,W):
        a=[e for e in W if indexed(v,e[2])]
        assert a==[e for e in W if direct(v,e[2])]
        return a
    A=select(s,X);B=select(t,Y)
    legal=qualified=0
    best=(-1,-1);where=None
    for p,i,x in A:
        for q,j,y in B:
            if p==q:continue
            cross=all(c==d or not c or not d or u!=v for c,u in zip(s,x) for d,v in zip(t,y))
            assert indexed(s+t,x+y)==cross
            if cross:
                legal+=1
                def score(l,r):
                    values={u for u,c in zip(x,l) if c}
                    return sum(v in values for v,c in zip(y,r) if c)
                f=score(s,t);g=score(*masks)
                qualified+=f>=4 and g>=2
                if (f,g)>best:best=f,g;where=p,i,q,j
    return dict(local=[len(A),len(B)],sizes=[len(X),len(Y)],
                menu=sum(p!=q for p,_,_ in X for q,_,_ in Y),joint=legal,qualified=qualified,
                best=best if where else None,example=where)

def checks(w):
    # Split the first occurrence of every letter in each word from its interiors.
    from screen import rng
    for i in range(1,25):
        r=rng('split',i)
        tags=[(c,k==0) for group in w for v in group for k,c in enumerate(v)]
        keys=list(dict.fromkeys(tags))
        wire=dict(zip(keys,r.sample(range(83),len(keys))))
        x=[wire[z] for z in tags]
        s=[c for c,_ in tags]
        assert direct(s,x) and indexed(s,x)
        a,b=r.choice([(j,k) for j,c in enumerate(s) for k,d in enumerate(s) if c!=d])
        x[b]=x[a]
        assert not direct(s,x) and not indexed(s,x)

if __name__=='__main__':
    start=time.monotonic()
    w=source();rows=read()
    checks(w)
    d={arm:solve(w,arm,rows) for arm in ['full','mask','delete']}
    d['seconds']=time.monotonic()-start
    print(d)
    (OUT/'refine.json').write_text(json.dumps(d,indent=1)+'\n')
