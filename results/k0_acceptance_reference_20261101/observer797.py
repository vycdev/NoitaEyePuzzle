"""Independent physical observer, written before the marginal implementation.
Only binary64 draw boundaries, actual array exchanges and card locations.
"""
from itertools import product
B=2**32
def below(u,n): return int((u/B)*n)
def branch(u): return below(u,10**9)/10**9 < .015673386
def cuts(n):
    if n<1: raise ValueError('INVALID_DOMAIN')
    out=[]
    for k in range(n+1):
        lo,hi=0,B
        while lo<hi:
            m=(lo+hi)//2
            if below(m,n)<k:lo=m+1
            else:hi=m
        out.append(lo)
    return out
def branch_cut():
    lo,hi=0,B
    while lo<hi:
        m=(lo+hi)//2
        if branch(m):lo=m+1
        else:hi=m
    return lo
def domain(n,wf,wn,w):
    return (len(wf)>=2 and len(wn)>=2 and len(set(wf+wn))==len(wf+wn)
       and set(w)==set(wf+wn) and len(w)==len(set(w))
       and all(type(x) is int and 0<=x<n for x in wf+wn))
def extract(n,wf,wn,w,words):
    if not domain(n,wf,wn,w): raise ValueError('INVALID_DOMAIN')
    assert len(words)==24 and all(type(u) is int and 0<=u<B for u in words)
    pairs=[]
    for j in range(0,24,3):
        x=w[below(words[j],len(w))];cross=branch(words[j+1])
        pool=(wn if cross else wf) if x in wf else (wf if cross else wn)
        ys=[y for y in pool if y!=x]
        assert ys
        pairs.append((x,ys[below(words[j+2],len(ys))]))
    return pairs
def replay(n,pairs):
    cards=list(range(n));loc=list(range(n));history=[]
    for x,y in pairs:
        assert x!=y and 0<=x<n and 0<=y<n
        a,b=cards[x],cards[y];cards[x],cards[y]=b,a
        loc[a],loc[b]=y,x
        assert all(cards[loc[t]]==t for t in range(n))
        history.append(loc[:])
    return cards,loc,history
def accepted(s,read,a,pairs):
    cards,loc,_=replay(len(s),pairs)
    action=[s[t] for t in cards]
    direct=all(action[p]!=read[a] for p in read)
    assert direct == (loc[s.index(read[a])] not in read)
    return direct
def physical_edges(n,wf,wn,w):
    if not domain(n,wf,wn,w):raise ValueError('INVALID_DOMAIN')
    xc=cuts(len(w));bc=branch_cut();out=[]
    for i,x in enumerate(w):
        for cross,mass in [(False,B-bc),(True,bc)]:
            pool=(wn if cross else wf) if x in wf else (wf if cross else wn)
            ys=[y for y in pool if y!=x];yc=cuts(len(ys))
            for j,y in enumerate(ys):
                out.append((x,y,(xc[i+1]-xc[i])*mass*(yc[j+1]-yc[j])))
    assert sum(v for _,_,v in out)==B**3
    return out
def full_distribution(n,wf,wn,w,cross_override=None):
    edges=physical_edges(n,wf,wn,w)
    if cross_override is not None:
        old=branch_cut();new=cross_override
        edges=[(x,y,m//(old if ((x in wf)!=(y in wf)) else B-old)
                   *(new if ((x in wf)!=(y in wf)) else B-new)) for x,y,m in edges]
    states={tuple(range(n)):1}
    for step in range(8):
        nxt={}
        for cards,weight in states.items():
            for x,y,m in edges:
                z=list(cards);z[x],z[y]=z[y],z[x];z=tuple(z)
                nxt[z]=nxt.get(z,0)+weight*m
        states=nxt
        assert sum(states.values())==B**(3*(step+1))
    return states
