"""Half-draw certificate. Only event ranks are used, even the turn on each visit is free."""
from model import *
from collections import defaultdict
from itertools import product
import time

def width(b):
    n=len(b)
    pools=L.make_pools(b)
    return min((v+ [j+n for j in v])[i+len(v)//2]-x
               for v in pools.values() for i,x in enumerate(v))

def check(b):
    n=len(b)
    d=width(b)
    for a in range(n):
        seq=b[a:]+b[:a]
        assert all(2*x<=b.count(c) for c,x in Counter(seq[:d]).items())
        for y in range(n):
            if d<=y<n-d:continue
            for s in 'RF':
                l,h=C.bins(b.count(seq[y]),seq[:y].count(seq[y]),s)
                if y<d:assert h<=Fraction(1,2)
                if y>=n-d:assert l>=Fraction(1,2)
    assert any(2*x>b.count(c) for a in range(n) for c,x in Counter((b[a:]+b[:a])[:d+1]).items())
    return d

def analyse(ev):
    clocks=defaultdict(list)
    for g,y,t in ev: clocks[t].append(y)
    cut={t:max(min(v)+1,82-max(v)) for t,v in clocks.items()}
    for t,v in clocks.items():
        assert cut[t]==min(max(a+1,82-b) for a in v for b in v)
    d,t=min((d,t) for t,d in cut.items())
    return [d,t,min(clocks[t]),max(clocks[t]),sum(q<=27 for q in cut.values()),sum(q<=22 for q in cut.values())]

def main():
    before=time.monotonic()
    count=0
    for n in range(1,8):
        for b in old.partitions(n):
            check(b);count+=1
    r=rng('cycle')
    widths={}
    for label,b in books().items():
        widths[label]=check(b)
    for lang in range(2):
        a=list(W.ALPHA[lang]); sizes=Counter(W.allocation(lang,82,'cycle'))
        for i in range(1000):
            r.shuffle(a)
            b=''.join(c for j in range(4) for c in a if sizes[c]>j)
            assert width(b)>=(27,22)[lang]
    from practice import material
    ok=0
    for arm,lang in product(('fixed','free'),range(2)):
        r=rng('width/'+arm+str(lang))
        for i in range(12):
            idx,B,f,s,b,a,dr=material(arm,lang,i,r)
            if not width(b):continue
            ws=[[W.C0[j],66,5][:f]+old.encode(B,f,s,b,a,dr,r.choices(W.ALPHA[lang],k=length-f)) for j,length in enumerate(old.P.LENS)]
            ev,full=ranks(ws,B,f)
            assert analyse(ev)[0]>width(b)
            ok+=1
    rows=[]
    for name,ws,D in packets():
        for deck,f in product(D,(1,3)):
            ev,full=ranks(ws,D[deck],f)
            if ev is None:continue
            row=[name,deck,f]+analyse(ev)
            if name=='eye': print(row)
            rows.append(row)
    save('width.json',dict(tiny=count,random=2000,practice=ok,widths=widths,fields='name deck frame d t low high conflicts27 conflicts22',rows=rows,elapsed=time.monotonic()-before))

if __name__=='__main__':main()
