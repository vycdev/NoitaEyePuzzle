"""Oriented disjoint triples. No language variables."""
from hashlib import sha256
from random import Random
from time import process_time
from pathlib import Path
import json

OUT = Path('results/work/W656')


def rng(arm, i):
    return Random(int.from_bytes(sha256(f'W656|{arm}|{i}'.encode()).digest(), 'big'))


def save(name, obj):
    (OUT/(name+'.json')).write_text(json.dumps(obj,separators=(',',':'))+'\n')


def rows(classes, n, fill):
    out = []
    for group in classes:
        p = list(range(n))
        for a,b,c in group:
            assert len({a,b,c}) == 3 and all(p[x]==x for x in (a,b,c))
            p[a],p[b],p[c] = b,c,a
        if fill:
            it = iter(x for x in range(n) if p[x]==x)
            for a,b,c in zip(it,it,it):
                p[a],p[b],p[c] = b,c,a
        out.append(p)
    return out


def verify(bank, edges, n, k, fill):
    assert len(bank)==k
    cover = set()
    for p in bank:
        assert sorted(p)==list(range(n))
        assert all(p[p[p[x]]]==x for x in range(n))
        assert not fill or sum(x==v for x,v in enumerate(p))<=2
        cover.update(enumerate(p))
    assert all(e in cover for e in edges)


def search(edges,n,k,deadline,greedy=False,rand=None,unique=False):
    """DFS with identical free-set symmetry. Mutate masks and demands in place."""
    used = set()
    left = set(edges)
    assert all(x!=y for x,y in left)
    free = [(1<<k)-1]*n
    out,inc = [0]*n,[0]*n
    bank = [[] for _ in range(k)]
    for x,y in left:
        out[x]+=1
        inc[y]+=1
    def visit():
        if process_time()>deadline:
            raise TimeoutError
        if not left:
            return True
        slack = [bin(f).count('1')-max(a,b) for f,a,b in zip(free,out,inc)]
        if min(slack)<0:
            return False
        x,y = min(left,key=lambda e:(bin(free[e[0]]&free[e[1]]).count('1'),
                                      min(slack[e[0]],slack[e[1]]),sum(slack[v] for v in e),e))
        common = free[x]&free[y]
        if not common:
            return False
        cand = []
        for z in range(n):
            if z in (x,y) or not common&free[z]:
                continue
            if unique and ((y,z) in used or (z,x) in used):
                continue
            a,b = (y,z) in left,(z,x) in left
            if (not a and (out[y]==bin(free[y]).count('1') or inc[z]==bin(free[z]).count('1'))
                or not b and (inc[x]==bin(free[x]).count('1') or out[z]==bin(free[z]).count('1'))):
                continue
            cand.append((-(a+b),-slack[z] if not (a and b) else slack[z],
                         rand.random() if rand else z,z))
        for *_,z in sorted(cand):
            options = []
            seen = set()
            mask = common&free[z]
            while mask:
                bit = mask&-mask
                mask ^= bit
                r = bit.bit_length()-1
                if not greedy:
                    sig = tuple(bool(f&bit) for f in free)
                    if sig in seen:
                        continue
                    seen.add(sig)
                options.append((len(bank[r]),rand.random() if rand else r,r))
            cut = [(u,v) for u,v in ((x,y),(y,z),(z,x)) if (u,v) in left]
            for _,__,r in sorted(options):
                for v in (x,y,z):
                    free[v] ^= 1<<r
                for u,v in cut:
                    out[u]-=1
                    inc[v]-=1
                    left.remove((u,v))
                if unique:
                    used.update(((x,y),(y,z),(z,x)))
                bank[r].append((x,y,z))
                if visit():
                    return True
                bank[r].pop()
                if unique:
                    used.difference_update(((x,y),(y,z),(z,x)))
                for u,v in cut:
                    out[u]+=1
                    inc[v]+=1
                    left.add((u,v))
                for v in (x,y,z):
                    free[v] ^= 1<<r
                if greedy:
                    return False
        return False
    return bank if visit() else None
