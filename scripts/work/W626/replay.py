"""Reconcile every histogram by intersecting bit sets of literal pair constraints."""
from fold import *
from collections import defaultdict

def pairbits(z,limit):
    seen=defaultdict(list)
    eq=[0]*limit
    for j,x in enumerate(z):
        for i in reversed(seen[x]):
            if j-i>=limit:
                break
            eq[j-i] |= 1<<i
        seen[x].append(j)
    return eq

def scan(eq,y,starts,cuts):
    valid=(1<<starts)-1
    whole=cuts & (cuts>>len(y))
    rows=[[0]*(len(y)+1) for _ in range(2)]
    best=[None,None]
    for j in range(len(y)+1):
        orig=valid
        if j==len(y):
            valid=0
        else:
            for i in range(j):
                same=eq[j-i]>>i
                valid &= same if y[i]==y[j] else ~same
                if not valid:
                    break
        lost=orig^valid
        for c,bits in enumerate((lost&whole,lost&~whole)):
            if bits:
                rows[c][j]=bin(bits).count('1')
                best[c]=(j,(bits&-bits).bit_length()-1)
        if not valid:
            break
    return rows,best

def main():
    start=perf_counter()
    _,yy,_=eyes()
    check={}
    total=0
    for lang in BOOKS:
        vv=verse(lang)
        for s,r in product(range(2),repeat=2):
            key=f'{lang}-{s}{r}'
            stats=[[[0]*(L+1) for L in W] for _ in range(2)]
            best=[[None]*9 for _ in range(2)]
            for h,words in enumerate(vv,1):
                a,b=literal(words,s,r)
                eq=pairbits(a,max(W))
                cuts=sum(1<<j for j in b)
                for k,y in enumerate(yy):
                    n=len(a)-len(y)+1
                    if n<=0:
                        continue
                    total+=n
                    rows,bb=scan(eq,y,n,cuts)
                    for c in range(2):
                        v=stats[c][k]
                        for j,f in enumerate(rows[c]):
                            v[j]+=f
                        if bb[c] and (best[c][k] is None or bb[c][0]>best[c][k][0]):
                            best[c][k]=[bb[c][0],h,bb[c][1]]
            check[key]=dict(hist=stats,best=best)
            print(key,total,flush=True)
    ref=json.loads((OUT/'primary.json').read_text())
    for key,row in check.items():
        for col,x in row.items():
            assert ref['rows'][key][col]==x
    save('replay',dict(total=total,elapsed=perf_counter()-start,matched=list(check)))
if __name__=='__main__':
    main()
