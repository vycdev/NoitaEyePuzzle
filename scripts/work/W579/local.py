"""Hall certificates on Cartesian products of start ranges."""
from functools import lru_cache
import itertools
from math import prod
from time import monotonic
import json

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from sun import OUT, SEG, load, forward, locations, books, rng, T


def deficiency(masks):
    """Augment paths from narrowest rows. A failed tree gives a Hall obstruction."""
    n = len(masks)
    owner = [-1]*n
    full = (1<<n)-1
    free = full
    for i in sorted(range(n),key=lambda j:masks[j].bit_count()):
        q = masks[i]&free
        if q:
            bit = q & -q
            free ^= bit
            owner[bit.bit_length()-1] = i
            continue
        tree = []
        seen = 0
        def extend(x):
            nonlocal seen,free
            tree.append(x)
            while (options:=masks[x]&~seen):
                bit = options & -options
                seen |= bit
                j = bit.bit_length()-1
                if owner[j]<0 or extend(owner[j]):
                    owner[j] = x
                    free &= ~bit
                    return True
            return False
        if not extend(i):
            assert seen.bit_count()<len(tree)
            return tree
    return []


def tiny():
    gen = rng('local',0)
    for n in range(2,8):
        for _ in range(48):
            masks = [gen.randrange(1<<n) for j in range(n)]
            tree = deficiency(masks)
            assert bool(tree)!=any(all(masks[i]>>j&1 for i,j in enumerate(p))
                                    for p in itertools.permutations(range(n)))
            if tree:
                u = 0
                for x in tree:
                    u |= masks[x]
                assert u.bit_count()<len(set(tree))


class Search:
    def __init__(self,rows,arm):
        self.rows = rows
        self.n = 83
        self.bank = [sum(1<<int(x) for x in v[:30]) for v in forward(SEG)[arm]]
        self.path = locations(SEG)[arm]<30
        self.deadline = monotonic()+900

    def audit(self,box,m,tree):
        # Reconstruct the common interval from the extreme starts.
        if tree:
            union = 0
            for card in tree:
                mask = (1<<83)-1
                for i,a,b in box:
                    mask &= self.independent(i,b,a+m,card)
                union |= mask
            assert union.bit_count()<len(set(tree))
        else:
            legal = np.ones((83,83),dtype=bool)
            for i,a,b in box:
                assert a==b
                for t in range(a,a+m):
                    legal[self.rows[i][t]] &= self.path[t]
            assert min(maximum_bipartite_matching(csr_matrix(legal)))>=0

    @lru_cache(maxsize=200000)
    def independent(self,i,l,r,card):
        if r<=l:
            return (1<<83)-1
        sites = self.occ[i][card]
        times = [t for t in sites if l<=t<r]
        if not times:
            return (1<<83)-1
        legal = self.path[times].all(axis=0)
        return int.from_bytes(np.packbits(legal,bitorder='little').tobytes(),'little')

    def test(self,m,anchored,audit=False):
        rows = self.rows
        if audit:
            self.occ = [[[j for j,z in enumerate(row) if z==c] for c in range(83)] for row in rows]
        @lru_cache(maxsize=50000)
        def core(i,a,b):
            masks = [(1<<83)-1]*83
            for t in range(b,a+m):
                masks[rows[i][t]] &= self.bank[t]
            return masks
        calls = rejected = boxes = 0
        def descend(box):
            nonlocal calls,rejected,boxes
            calls += 1
            if calls%1024==0 and monotonic()>self.deadline:
                raise TimeoutError
            w,j = max((b-a,j) for j,(_,a,b) in enumerate(box))
            if w<m:
                x,y,z = [core(*part) for part in box]
                tree = deficiency([a&b&c for a,b,c in zip(x,y,z)])
                if tree or w==0:
                    if audit:
                        self.audit(box,m,tree)
                    if tree:
                        rejected += prod(b-a+1 for _,a,b in box)
                        boxes += 1
                        return None
                    return [(i,a) for i,a,b in box]
            i,a,b = box[j]
            split = (a+b)//2
            for u,v in [(a,split),(split+1,b)]:
                ans = descend(box[:j]+[(i,u,v)]+box[j+1:])
                if ans:
                    return ans
        parts = [(i,0,0 if anchored else len(r)-m) for i,r in enumerate(rows) if len(r)>=m]
        combos = list(itertools.combinations(parts,3))
        total = sum(prod(b-a+1 for _,a,b in box) for box in combos)
        ans = None
        for box in combos:
            ans = descend(list(box))
            if ans:
                break
        assert ans or total==rejected
        core.cache_clear()
        return dict(m=m,hit=ans,calls=calls,deficient=boxes,rejected=rejected,total=total)

    def limit(self,anchored):
        lo,hi = 0,sorted(map(len,self.rows))[-3]+1
        steps = []
        while hi-lo>1:
            mid = (hi+lo)//2
            r = self.test(mid,anchored)
            steps.append(r)
            if r['hit']:
                lo = mid
            else:
                hi = mid
        a,b = self.test(lo,anchored,True),self.test(hi,anchored,True)
        assert a['hit'] and not b['hit']
        print(anchored,a,b,flush=True)
        return dict(lower=a,upper=b,steps=steps)


def run():
    start = monotonic()
    tiny()
    for K in books():
        for arm,f in enumerate(forward(SEG)):
            v = [f[np.arange(T),list(book[:T])].tolist() for book in K[:3]]
            assert Search(v,arm).test(T,False,True)['hit']
    rows = [r[1:] for r in load().values()]
    result = []
    for arm in range(2):
        s = Search(rows,arm)
        r = {}
        for tag in ('anchored','any'):
            try:
                r[tag] = s.limit(tag=='anchored')
            except TimeoutError:
                r[tag] = 'UNKNOWN'
                break
        result.append(r)
    (OUT/'local.json').write_text(json.dumps(dict(seconds=monotonic()-start,arms=result),indent=1)+'\n')


if __name__=='__main__':
    run()
