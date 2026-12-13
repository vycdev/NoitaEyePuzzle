"""Sharp tradeoff between general permutation rows and reciprocal rows."""
from importlib.util import module_from_spec, spec_from_file_location
import time
from bank import rng, color, complete
from check import read_csv
from run import save

spec = spec_from_file_location('directed', 'scripts/work/W426/bank.py')
directed = module_from_spec(spec)
spec.loader.exec_module(directed)


def select(arcs, s, r, rand):
    # Residual in/out lists updated together when a pair becomes reciprocal.
    out = [set() for _ in range(83)]
    inc = [set() for _ in range(83)]
    for x,y in arcs:
        out[x].add(y)
        inc[y].add(x)
    slots = [s]*83
    kept = set()
    while True:
        candidates = []
        for v in range(83):
            a = max(0,len(out[v])-r)
            b = max(0,len(inc[v])-r)
            if a+b:
                need = max(a,b,a+b-len(out[v]&inc[v]))
                if need > slots[v]:
                    return
                candidates.append((slots[v]-need,-need,rand.random(),v))
        if not candidates:
            return kept,out
        v = min(candidates)[-1]
        dest, back = (out,inc) if len(out[v]) >= len(inc[v]) else (inc,out)
        options = [w for w in sorted(dest[v]) if slots[w]]
        if not options:
            return
        w = max(options, key=lambda x: (int(x in back[v] and len(back[v])>r),
                                        int(len(back[x])>r), slots[x]+rand.random()*4))
        kept.add(tuple(sorted((v,w))))
        slots[w] -= 1
        slots[v] -= 1
        for a,b in [(v,w),(w,v)]:
            out[a].discard(b)
            inc[b].discard(a)


def construct(arcs, k, t):
    r = 32-k
    s = k-r
    for i in range(2048):
        picked = select(arcs,s,r,rng(f'mix-{t}-{k}',i))
        if picked is None:
            continue
        kept, other = picked
        if r:
            regular, _ = directed.complete(other,directed.allowed_rows(83,True),r)
            if regular is None:
                continue
            general = directed.decompose(regular)
        else:
            assert not any(other)
            general = []
        proof = color(kept,s)
        rows = complete(proof['classes'],83,True)+general
        return dict(k=k, r=r, bank=rows, attempt=i, reciprocal_edges=len(kept))
    raise RuntimeError('mixed cap')


def check(pairs, result):
    pairs = list(pairs)
    k,r,bank = (result[key] for key in ('k','r','bank'))
    assert len(bank) == k and r == 32-k
    assert all(sorted(row) == list(range(83)) for row in bank)
    flags = [any(row[row[i]] != i for i in range(83)) for row in bank]
    assert sum(flags) == r
    assert all(sum(x == y for x,y in enumerate(row)) == 1
               for row, flag in zip(bank,flags) if not flag)
    for x,y in pairs:
        assert any(p[x] == y for p in bank)
    neighbors = set()
    for p in bank:
        neighbors.update((p[26],p.index(26)))
    assert len(neighbors) == 32
    assert neighbors == {x+y-26 for x,y in pairs if 26 in (x,y)}


def controls():
    for r in range(14):
        k = 32-r
        others = [x for x in range(83) if x != 26]
        rows = []
        for j in range(k):
            p = list(range(83))
            y = others[j]
            if j < r:
                z = others[k+j]
                p[26],p[y],p[z] = y,z,26
            else:
                p = [(26+y-i)%83 for i in range(83)]
            rows.append(p)
        star = [(26,p[26]) for p in rows]+[(p.index(26),26) for p in rows]
        result = dict(k=k,r=r,bank=rows)
        check(star,result)
        bad = star+[(26,others[32])]
        assert len({x+y-26 for x,y in bad}) > k+r
        try:
            check(bad,result)
        except AssertionError:
            continue
        raise ValueError('extra neighbor missed')


if __name__ == '__main__':
    start = time.perf_counter()
    controls()
    packet = [r[1:] for r in read_csv()]
    results = []
    for t in (0,1):
        pairs = [(x,y) for b in packet for x,y in zip(b[t:],b[t+1:])]
        assert len({y for x,y in pairs if x == 26}) == 19
        data = []
        for k in range(19,33):
            result = construct(set(pairs),k,t)
            check(pairs,result)
            print(t,k,result['r'],result['reciprocal_edges'],result['attempt'])
            data.append(result)
        results.append(data)
    save('mixed',results)
    print('total',time.perf_counter()-start)
