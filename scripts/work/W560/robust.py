"""Distance from exact equality, ignoring cells without moving any window."""
import itertools as it
import json
from collections import Counter
from functools import lru_cache
from time import monotonic
from screen import OUT, data, menu, extract, mismatch, code, describe


@lru_cache(None)
def cover(edges):
    if not edges:
        return ()
    # Either endpoint of the first conflict must be dropped.
    return min(((v,)+cover(tuple(e for e in edges if v not in e)) for v in edges[0]),key=len)


def independent(adj,remaining):
    # Either remove a vertex or preserve it and lose all neighbors.
    if not remaining:
        return 0
    v = max(remaining,key=lambda u:len(adj[u]&remaining))
    n = adj[v]&remaining
    if not n:
        return 0
    rest = remaining-{v}
    return min(1+independent(adj,rest),len(n)+independent(adj,rest-n))


def main():
    start = monotonic()
    b = data()
    hist = Counter()
    best = None
    local = Counter()
    prefix = Counter()
    pass_masks = {}
    for k,g in enumerate(menu()):
        ws = g[3]
        t,x = ''.join(ws),extract(b,g)
        labels = [(i,j) for i,w in enumerate(ws) for j in range(len(w))]
        for i,j in it.combinations(range(len(t)),2):
            if t[i]==t[j]:
                pair = labels[i],labels[j]
                pass_masks.setdefault(pair,0)
                if x[i]==x[j]:
                    pass_masks[pair] |= 1<<k
        pos = 0
        ok = True
        for i,w in enumerate(ws):
            end = pos+len(w)
            ok &= code(w)==code(x[pos:end])
            local[i+1]+=ok
            prefix[i+1]+=code(t[:end])==code(x[:end])
            pos = end
        edges = sorted(mismatch(t,x))
        drop = cover(tuple(edges))
        cover.cache_clear()
        adj = [set() for _ in x]
        for i,j in edges:
            adj[i].add(j)
            adj[j].add(i)
        assert independent(adj,set(range(len(x))))==len(drop)
        keep = sorted(set(range(len(x)))-set(drop))
        assert code([t[i] for i in keep])==code([x[i] for i in keep])
        hist[len(drop)]+=1
        if best is None or len(drop)<len(best[1]):
            best = describe(g),drop
    def intersection(sub):
        m = (1<<(k+1))-1
        for pair in sub:
            m &= pass_masks[pair]
        return m
    for n in range(1,len(pass_masks)+1):
        dead = [s for s in it.combinations(pass_masks,n) if not intersection(s)]
        if dead:
            break
    cert = dead[0]
    witnesses = []
    for p in cert:
        mask = intersection(set(cert)-{p})
        assert mask
        witnesses.append((mask&-mask).bit_length()-1)
    result = dict(cover=hist,best=best,local=local,prefix=prefix,equalities=len(pass_masks),
                  min_cores=len(dead),core=cert,omit_witness_indices=witnesses,
                  passes={str(p):bin(m).count('1') for p,m in pass_masks.items()},
                  elapsed=monotonic()-start)
    print(result)
    (OUT/'robust.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
