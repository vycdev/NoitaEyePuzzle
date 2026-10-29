#!/usr/bin/env python3
"""Step 301 partial synthetic probe; no public ciphertext input."""
import itertools, json, time
from pathlib import Path


def direct(a, b):
    f, inv = {}, {}
    for x, y in zip(a, b):
        if (x in f and f[x] != y) or (y in inv and inv[y] != x):
            return False
        f[x], inv[y] = y, x
    return len(a) == len(b)


def kernel(a, b):
    return len(a) == len(b) and all((a[i] == a[j]) == (b[i] == b[j])
                                    for i in range(len(a)) for j in range(i))


def grow(a, b, l, r, side, reset):
    # First failing position is checked before a boundary can be reported.
    f, inv = {}, {}
    initial = [] if reset else list(zip(a[l:r], b[l:r]))
    for x, y in initial:
        f[x], inv[y] = y, x
    n = 0
    while True:
        p = l - 1 - n if side == 'left' else r + n
        if p < 0 or p >= len(a) or p >= len(b):
            return n, ('boundary', p < 0 or p >= len(a), p < 0 or p >= len(b))
        x, y = a[p], b[p]
        # Forward takes precedence when both conflicts occur.
        if x in f and f[x] != y:
            return n, ('forward', p, x, y, f[x])
        if y in inv and inv[y] != x:
            return n, ('inverse', p, x, y, inv[y])
        f[x], inv[y] = y, x
        n += 1


def brute(a, b, l, r, side, reset):
    n = 0
    while True:
        p = l - 1 - n if side == 'left' else r + n
        if p < 0 or p >= len(a) or p >= len(b):
            return n, ('boundary', p < 0 or p >= len(a), p < 0 or p >= len(b))
        ix = list(range(l, r)) if not reset else []
        ix += ([l-1-k for k in range(n+1)] if side == 'left' else [r+k for k in range(n+1)])
        if not kernel([a[k] for k in ix], [b[k] for k in ix]):
            # Classify independent equality violations and first prior witness.
            prior = ix[:-1]; x, y = a[p], b[p]
            fs = [k for k in prior if a[k] == x and b[k] != y]
            ins = [k for k in prior if b[k] == y and a[k] != x]
            if fs: return n, ('forward', p, x, y, b[fs[0]])
            assert ins
            return n, ('inverse', p, x, y, a[ins[0]])
        n += 1


def seqs(base,n): return itertools.product(range(base), repeat=n)

def run():
    start = time.monotonic(); pairs = contexts = 0
    for base, maxn in ((3,5),(2,8)):
        for n in range(maxn+1):
            vals=list(seqs(base,n))
            for a in vals:
                for b in vals:
                    assert direct(a,b) == kernel(a,b)
                    pairs += 1
    for n in range(1,7):
        vals=list(seqs(2,n))
        for a in vals:
            for b in vals:
                for l in range(n):
                    for r in range(l+1,n+1):
                        if not kernel(a[l:r], b[l:r]): continue
                        for side in ('left','right'):
                            for reset in (False,True):
                                assert grow(a,b,l,r,side,reset) == brute(a,b,l,r,side,reset)
                                contexts += 1
    # Unequal right boundary and asymmetric start boundary, collisions and relabel.
    assert grow([0,1],[2,3,4],0,1,'right',False)[1][0] == 'boundary'
    assert grow([0,0],[1,2],1,2,'left',False)[1][0] == 'forward'
    assert grow([0,1],[2,2],1,2,'left',False)[1][0] == 'inverse'
    assert direct([0,1,0],[2,3,2]) and kernel([9,8,9],[7,6,7])
    # A reset flank can be bijective yet conflict with the retained core.
    assert direct([0],[1]) and direct([0],[2]) and not direct([0,0],[1,2])
    # A fresh pair permits a nonzero legal extension; then boundary is explicit.
    assert grow([0,1],[2,3],0,1,'right',False) == (1, ('boundary',True,True))
    # Forward wins when the same candidate also violates the inverse map.
    assert grow([0,1,0],[2,3,3],0,2,'right',False)[1][0] == 'forward'
    # A global bijection preserves literal and pattern relations; separate ones
    # preserve only pattern relations.
    a,b=[0,1,0],[0,2,0]
    g=lambda s:[{0:7,1:8,2:9}[x] for x in s]
    assert [x==y for x,y in zip(a,b)] == [x==y for x,y in zip(g(a),g(b))]
    assert kernel(a,b) == kernel([10+x for x in a],[20+x for x in b])
    assert (7-3)==4 and (3-7)==-4
    result={'status':'PARTIAL_PASS','pairs':pairs,'context_checks':contexts,
            'seconds':time.monotonic()-start,'scope':'synthetic only; not the full pipeline pilot'}
    print(json.dumps(result,indent=2))
    Path(__file__).with_name('SYNTHETIC_PROBE.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__ == '__main__': run()
