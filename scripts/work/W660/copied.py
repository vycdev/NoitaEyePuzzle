"""Erasures with unchanged letters retained under homophonic spelling."""
from source import *
from anchor import common
from itertools import combinations

def cost(t,w,must):
    req={}
    d=defaultdict(Counter)
    for k,(c,v) in enumerate(zip(t,w)):
        if k in must and req.setdefault(v,c)!=c:return None
        d[v][c]+=1
    return len(t)-sum(x[req[v]] if v in req else max(x.values()) for v,x in d.items())

def replay(t,w,must):
    # For each symbol enumerate deletion subsets until the survivors agree.
    total=0
    for v in set(w):
        ids=[i for i,c in enumerate(w) if c==v]
        if len(ids)<2:continue
        for n in range(len(ids)+1):
            if any(not must.intersection(mask) and len({t[i] for i in ids if i not in mask})<=1
                   for mask in combinations(ids,n)):
                total+=n
                break
        else:return None
    return total

def run():
    t0=time.perf_counter()
    arms,lines,_,_=roster()
    X=physical()[0]
    seq=encode(lines)
    out={}
    for k in range(1,151):
        r=rng('obligatory',k)
        t=r.choices('ABC',k=11);w=r.choices(range(4),k=11)
        m=set(r.sample(range(11),5))
        assert cost(t,w,m)==replay(t,w,m)
    for arm,ps in arms.items():
        h=Counter();examples=[];checked=0;later=0
        for i,j in ps:
            a,b=[''.join(seq[k]).upper() for k in (i,j)]
            e=[(m,r) for m,r in common(lines[i][0],lines[j][0]) if seq[i][0][m]==seq[j][0][r]]
            must={u for u,v in e}|{len(a)+v for u,v in e}
            d=defaultdict(list)
            for p,row in enumerate(X):
                for s in range(len(row)+1-len(a)):
                    d[bytes(row[s+u] for u,v in e)].append((p,s))
            for q,row in enumerate(X):
                for t in range(len(row)+1-len(b)):
                    for p,s in d[bytes(row[t+v] for u,v in e)]:
                        if p==q:continue
                        checked+=1
                        w=X[p][s:s+len(a)]+row[t:t+len(b)]
                        z=cost(a+b,w,must)
                        assert z==replay(a+b,w,must)
                        if z is None:continue
                        if not h or z<min(h):examples=[]
                        h[z]+=1
                        later+=min(s,t)>=23
                        if z==min(h):examples.append([i,j,p,s,q,t,len(w),len(must)])
        out[arm]=dict(checked=checked,hist=h,late=later,best=examples)
        print(arm,checked,sum(h.values()),later,min(h,default=None),examples[:4])
    out['seconds']=time.perf_counter()-t0
    save('copied',out)
if __name__=='__main__':run()
