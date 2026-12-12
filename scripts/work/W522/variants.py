"""Finite local tests for private sign sets, no letter names or fitted key."""
from itertools import product, permutations, combinations
import time, json
from screen import OUT, eye, save, ties


def pattern(seq):
    kinds = list(dict.fromkeys(seq))
    return ''.join(chr(65+kinds.index(x)) for x in seq)


def components(g):
    # Equivalence closure of aligned sites and equal signs.
    sets = [{i} for i in range(37)]
    for i,j in ties(g)|{(a,a+28) for a in range(9)}:
        a,b = (next(x for x in sets if p in x) for p in (i,j))
        if a!=b:
            a.update(b)
            sets.remove(b)
    return [sorted(p) for p in sets]


def cuts(seq,k):
    if len(set(seq))>k:
        return []
    result = []
    for skip in range(k):
        blocks = {}
        for j,c in enumerate(seq):
            block = blocks.setdefault((skip+j)//k,set())
            if c in block:
                break
            block.add(c)
        else:
            result.append(skip)
    return result


def automaton(seq,k):
    if len(set(seq))>k:
        return []
    # Enumerate possible hidden prefixes, then propagate unused pool members.
    pool = set('ABCDEFG'[:k])
    out = []
    for skip in range(k):
        states = {frozenset(pool-set(p)) for p in combinations(pool,skip)}
        for c in seq:
            states = {frozenset((s-{c}) or pool) for s in states if c in s}
        if states:
            out.append(skip)
    return out


def wheel(seq):
    p = next(k for k in range(1,len(seq)+1) if seq[k:]==seq[:-k])
    q = next(k for k in range(1,len(seq)+1)
             if any(all(c==a[i%k] for i,c in enumerate(seq))
                    for a in product(sorted(set(seq)),repeat=k)))
    assert p==q
    return p


def check(g):
    length = 37
    comp = components(g)
    forced = []
    for positions in comp:
        if len(positions)==1:
            continue
        seq = pattern([g[i] for i in positions])
        k = len(set(seq))
        projected = cuts(seq,k)
        assert projected==automaton(seq,k)
        assert len(seq)<=6
        first = [g[i] for i in positions if i<9]
        forced.append(dict(pos=positions,seq=seq,period=wheel(seq),
                           missing=len(set(seq))-len(set(first)) if len(first)>len(set(first)) else None,
                           projected_skips=projected))
    # No key or language. Build abstract occurrence groups carrying just
    # a relative equality pattern, then forget the names of all groups.
    assert sum(len(set(item['seq']))>2 for item in forced)==1
    assert max(x['period'] for x in forced)==6
    witnesses = {}
    for kind in ('batches3','wheel6'):
        output = [None]*length
        used = 0
        extra = iter([10,11])
        for r in forced:
            pos = r['pos'].copy()
            seq = r['seq']
            if kind=='batches3':
                if seq=='AABB':
                    pos.insert(2,next(extra))
                    seq = 'AACBB'
                assert cuts(seq,3)==automaton(seq,3) and cuts(seq,3)
                used += 3
            else:
                # Any length <=6 prefix can be completed using its own signs.
                assert len(seq)<=6
                used += len(set(seq))
            assert pos==sorted(pos)
            for i,c in zip(pos,seq):
                assert output[i] is None
                output[i] = (pos[0],c)
        for i in range(length):
            if output[i] is None:
                output[i] = (i,'A')
                used += 3 if kind=='batches3' else 1
        assert used<=83 and ties(output)==ties(g)
        assert all(output[i][0]==output[i+28][0] for i in range(9))
        witnesses[kind] = dict(private_sign_budget=used,matching_pairs=len(ties(output)))
    return forced,witnesses


if __name__ == '__main__':
    start = time.monotonic()
    g = eye()
    tests = 0
    for k in (1,2,3):
        for size in range(1,7):
            for seq in product('ABC'[:k],repeat=size):
                assert cuts(seq,k)==automaton(seq,k)
                tests += 1
    f,w = check(g)
    supplied = {}
    for row in json.loads((OUT/'screen.json').read_text())['detail']:
        s = row['text'].replace(' ','')
        if row['k']==2:
            supplied[s[:9]] = sorted(ties(g)-ties(s))
    out = dict(groups=f,certificates=w,supplied=supplied,automaton_cases=tests,
               seconds=time.monotonic()-start)
    print(out)
    save('variants.json',out)
