"""Shared-end constraints after cancelling different common prefixes."""
from collections import defaultdict
from core import *

def pairs(s):
    out={}
    for i,j in combinations(range(9),2):
        n=next(k for k,(x,y) in enumerate(zip(s[i],s[j])) if x!=y)
        out[i,j]=n
    return out

def run(inverse):
    start=time.monotonic()
    sets=masks_of_panels()
    s=cert.payloads()
    groups=local.subsets(s)
    lengths=pairs(s)
    def get(w,r,v):
        if not inverse:return local.pair(local.reduced(w,r,v))
        rel=audit.representative(w,r,v)
        if rel is None:return None
        (a,b),y=rel
        return (-b%257,a),y
    def equal(a,b):
        return audit.same(a,b) if inverse else a==b
    def reject(rel):
        if not inverse:return local.contradiction(rel)
        if not rel:return False
        for _,z in rel:
            remaining=[h for h,y in rel if not equal(y,z)]
            if not remaining or all(equal(h,remaining[0]) for h in remaining):return False
        return True
    missed=defaultdict(list)
    old=Counter()
    for r in range(257):
        for v in range(-1,257 if r<83 else 0):
            active=sets[:]
            cache={}
            def read(n,j):
                if (n,j) not in cache:cache[n,j]=get(s[j][n:],r,v)
                return cache[n,j]
            for n,J in groups:
                if not active:break
                rel={j:read(n,j) for j in J}
                active=[I for I in active if not reject([rel[j] for j in I if rel.get(j)])]
            for I in active:
                old[I]+=1
                possible=None
                for i,j in combinations(I[::-1] if inverse else I,2):
                    n=lengths[min(i,j),max(i,j)]
                    a,b=read(n,i),read(n,j)
                    if a is None or b is None or equal(a[0],b[0]):continue
                    if possible is None:possible=[a[1],b[1]]
                    else:possible=[x for x in possible if equal(x,a[1]) or equal(x,b[1])]
                    if not possible:break
                else:missed[I].append((r,v))
    assert len(old)==34
    out=dict(previous_unresolved=sum(old.values()),remaining=[[i,missed[i]] for i in sorted(missed)],
             certified=[I for I in sets if I not in missed])
    print(len(out['certified']),out['previous_unresolved'],sum(map(len,missed.values())),time.monotonic()-start)
    (TMP/('second.json' if inverse else 'first.json')).write_text(json.dumps(out))
if __name__=='__main__':
    if len(sys.argv)==2:run(sys.argv[1]=='inverse')
    else:
        a,b=[(TMP/x).read_text() for x in ('first.json','second.json')]
        assert a==b
        (OUT/'paircore.json').write_text(a+'\n')
