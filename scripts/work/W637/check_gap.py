"""Independent direct placement replay. Order B last-to-first, then A."""
import time,resource,itertools as it,json
from collections import Counter
from replay import source,read,tokens,OUT,names

def solve(words,rows):
    # Enumerate only the weaker, bare-letter condition. No double flag.
    chunks=[[],[]]
    for i,(group,row) in enumerate(zip(words,rows)):
        start=0
        for w in group:
            places=[]
            for j in range(start,len(row)-len(w)+1):
                pairs=set(zip(row[j:j+len(w)],w))
                if len({v for v,c in pairs})==len(pairs):
                    places.append((j,tuple(pairs)))
            chunks[i].append(places)
            start+=len(w)
    used={};count=Counter()
    def visit(i,k,end):
        count[i*6+k]+=1
        w=words[i][k]
        for j,pairs in chunks[i][k]:
            if j+len(w)>end:break
            if any(v in used and used[v]!=c for v,c in pairs):continue
            add=[v for v,c in pairs if v not in used]
            used.update(pairs)
            if k:
                if visit(i,k-1,j):return True
            elif not i or visit(0,5,len(rows[0])):return True
            for v in add:del used[v]
        return False
    return visit(1,5,len(rows[1])),count

if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(600,600))
    start=time.monotonic()
    w=source();r=read()
    order=list(dict.fromkeys(''.join(sum(w,[]))))
    for g in range(24):
        y=[[order.index(c) if c!='-' else 40 for c in ('-'*(g%5)).join(v)] for v in w]
        assert solve(w,y)[0]
        assert not solve(w,[[0]*len(y[0]),y[1]])[0]
    totals=Counter()
    for p,q in it.permutations(names,2):
        ok,n=solve(w,[r[p],r[q]])
        assert not ok,(p,q)
        totals.update(n)
    receipt=dict(calls=totals,seconds=time.monotonic()-start)
    print(receipt)
    (OUT/'check_gap.json').write_text(json.dumps(receipt,indent=1)+'\n')
