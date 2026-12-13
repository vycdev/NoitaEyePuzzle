"""Finite check independent of the rational-function reduction."""
from itertools import product
from time import monotonic
import json
from common import OUT

def check(p):
    def perm(t):
        return len(set(t))==p
    def shift(t,k):
        return tuple((v+k)%p for v in t)
    def fits(row,col):
        return all(x!=y for x,y in zip(row,col))
    # Enumerate every no-constant polynomial map through degree 3.
    maps=[]
    normalized=[]
    for a,b,c in product(range(p),repeat=3):
        t=tuple((a*x**3+b*x**2+c*x)%p for x in range(p))
        if perm(t):
            maps.append(t)
            if (a or b or c)==1:normalized.append(t)
    S=set(maps)
    assert len(S)==p*p-1
    # F(h,0) can be normalized by h affine and output affine; F(0,x)
    # then has zero constant and x scaling makes its leading coefficient one.
    seen=set()
    expected=set()
    candidates=0
    for d in (1,3):
        rows=[[shift(t,h**d) for t in maps] for h in range(4)]
        for r0 in normalized:
            expected.add(tuple(shift(r0,h**d) for h in range(p)))
            for r1 in rows[1]:
                if not fits(r0,r1):continue
                for r2 in rows[2]:
                    if not fits(r0,r2) or not fits(r1,r2):continue
                    for r3 in rows[3]:
                        if not fits(r0,r3) or not fits(r1,r3) or not fits(r2,r3):continue
                        candidates+=1
                        # Unique degree <=3 continuation down each column.
                        table=[r0,r1,r2,r3]
                        while len(table)<p:
                            nxt=tuple((4*a-6*b+4*c-e)%p for a,b,c,e in zip(*table[-4:][::-1]))
                            if not perm(nxt) or not all(fits(row,nxt) for row in table):break
                            table.append(nxt)
                        if len(table)==p:
                            # Row degree follows also from linear combination.
                            assert all(shift(row,-row[0]) in S for row in table)
                            seen.add(tuple(table))
    expected.add(tuple(tuple((h+x)**3%p for x in range(p)) for h in range(p)))
    assert expected<=seen
    if p>6: assert expected==seen
    return dict(p=p,perms=len(S),four_rows=candidates,normalized=len(seen),extra=len(seen-expected))

if __name__=='__main__':
    start=monotonic()
    info=dict(checks=[check(p) for p in (5,11)],seconds=monotonic()-start)
    (OUT/'bidegree.json').write_text(json.dumps(info,indent=1)+'\n')
    print(info)
