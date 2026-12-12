"""Follow-up 3. Count direct-product orders using bitsets and dense grids."""
from screen import OUT, np, read, windows, trie, permutations, json, perf_counter
from itertools import combinations
from functools import lru_cache
from math import prod

orders = np.array(list(permutations(range(5))))
N = 120**3
FULL = (1<<N)-1


@lru_cache(None)
def greater(slot,a,b):
    # Bits indexed by rank permutations A, B, C from slowest to fastest.
    unit = 120**(2-slot)
    block = (1<<unit)-1
    row = sum(block<<(unit*i) for i in range(120) if orders[i,a]>orders[i,b])
    for _ in range(slot):
        row = sum(row<<(120*unit*i) for i in range(120))
        unit *= 120
    return row


def test(w,cut=None):
    digits = [(v//25,v//5%5,v%5) for v in w]
    pairs = list(combinations(range(len(w)),2))
    if cut is not None:
        pairs = [(i,j) for i,j in pairs if not i<cut<=j]
    def good(i,j):
        return (greater(0,digits[j][0],digits[i][0]) |
                greater(1,digits[j][1],digits[i][1]) |
                greater(2,digits[j][2],digits[i][2]))
    def intersect(edges):
        remain = FULL
        for edge in edges:
            remain &= good(*edge)
            if not remain:
                break
        return remain
    allow = intersect(pairs)
    core = []
    if not allow:
        core = pairs.copy()
        for e in reversed(pairs):
            trial = [p for p in core if p!=e]
            if not intersect(trial):
                core = trial
    # Independent exhaustive enumeration, direct use of digits from base-5 strings.
    arr = np.array([[int(c) for c in np.base_repr(v,5).zfill(3)] for v in w])
    dims = [orders[:,arr[:,k]].reshape([120 if i==k else 1 for i in range(3)]+[len(w)])
            for k in range(3)]
    valid = np.ones((120,120,120),bool)
    for i,j in core or pairs:
        valid &= ~((dims[0][...,i]>=dims[0][...,j]) &
                   (dims[1][...,i]>=dims[1][...,j]) &
                   (dims[2][...,i]>=dims[2][...,j]))
    assert int.from_bytes(np.packbits(valid,bitorder='little').tobytes(),'little')==allow
    lex = []
    for order in permutations(range(3)):
        bits = FULL
        for ix,(i,j) in enumerate(zip(digits,digits[1:])):
            if ix+1==cut:
                continue
            k = next((k for k in order if i[k]!=j[k]),None)
            bits &= 0 if k is None else greater(k,j[k],i[k])
        # independent per-coordinate allowed order sets from all pairs
        masks = np.ones((3,120),bool)
        for i,j in pairs:
            k = next((k for k in order if arr[i,k]!=arr[j,k]),None)
            if k is None:
                masks[:] = False
                break
            masks[k] &= orders[:,arr[i,k]]<orders[:,arr[j,k]]
        assert bits.bit_count()==prod(map(int,masks.sum(1)))
        assert (bits & allow)==bits
        lex.append(bits.bit_count())
    return dict(values=w,compatible=allow.bit_count(),lex=lex,core=core)


def main():
    start = perf_counter()
    assert test(range(12))['lex'][0]>0
    assert test([0,1,6,5])['compatible']==0
    t = read()
    result = {}
    for key,rows in windows(t,trie(t)):
        for name,w in rows.items():
            for n in ([12,len(w)] if key.startswith('H') else [len(w)]):
                z = w[:n]
                if len(z)<12 or len(set(z))<len(z):
                    continue
                tag = key+'/'+name+'/'+str(n)
                result[tag] = [test([v for v,o in z if o==d]) for d in (0,1)]
                print(tag,result[tag])
    (OUT/'order.json').write_text(json.dumps(result)+'\n')
    print(perf_counter()-start)


if __name__=='__main__':
    main()
