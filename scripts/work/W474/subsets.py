"""Exact shared residue subsets by a parity-aware split join. No key inference."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
import time

from screen import OUT, load, physical


def modes():
    for k in range(1, 27):
        for kind in ("stream", "rows"):
            for side in ("left", "right"):
                for tail in ("all", "full"):
                    yield k,kind,side,tail
    for tail in ("all","full"):
        yield 26,"native","left",tail


def columns(w, mode):
    k,kind,side,tail = mode
    if kind == "native":
        return [r if tail == "all" or z == 26 else -1
                for z in w for r in range(z)][2:]
    sizes = [sum(w)-2] if kind == "stream" else [w[0]-2]+w[1:]
    out = []
    for z in sizes:
        c = [i % k if tail == "all" or i < z-z%k else -1 for i in range(z)]
        out.extend(c if side == "left" else reversed(c))
    return out


def direct(x, c, mask):
    y = [v for v,r in zip(x,c) if r >= 0 and mask & (1<<r)]
    return len(y)%83, sum(y)%83, (sum(y[::2])-sum(y[1::2]))%83


def count_paths(k, cc):
    # DP on the vector of cardinalities, with multiplicity and one example.
    weights = [Counter(c) for c in cc]
    states = {(0,)*len(cc): (1,0)}
    for r in range(k):
        delta = [w[r] for w in weights]
        nxt = states.copy()
        for v,(n,example) in states.items():
            dest = tuple((a+b)%83 for a,b in zip(v,delta))
            old,_ = nxt.get(dest,(0,0))
            nxt[dest] = (old+n, example | (1<<r))
        states = nxt
    assert sum(n for n,ex in states.values()) == 1<<k
    return states


@lru_cache(None)
def odd(n):
    return bin(n).count("1") & 1


def split_terms(xs, cc, h, alt):
    # For index i, sign = (-1)^popcount(mask & earlier_column_parities).
    # If chosen on one side, dependence on the other side is parity only.
    tables = [defaultdict(int),defaultdict(int)]
    lo = (1<<h)-1
    for p,(x,c) in enumerate(zip(xs,cc)):
        earlier = 0
        for v,r in zip(x,c):
            if r < 0:
                continue
            if r < h:
                tables[0][earlier>>h,r,earlier&lo,p] += v
            else:
                tables[1][earlier&lo,r-h,earlier>>h,p] += v
            if alt:
                earlier ^= 1<<r
    return tables


def half(width, table, needed, n):
    # Group by own parity signature for terms on the opposite side.
    # Cache nonzero signed contributions by the other side's prefix mask.
    keys = sorted({a for a,r,b,p in table})
    index = {v:i for i,v in enumerate(keys)}
    by_bit = [[] for _ in range(width)]
    for (a,r,b,p),v in table.items():
        by_bit[r].append((b,index[a]*n+p,v))
    groups = defaultdict(list)
    for m in range(1<<width):
        part = [0]*(len(keys)*n)
        bits = m
        while bits:
            bit = bits & -bits
            bits ^= bit
            for b,i,v in by_bit[bit.bit_length()-1]:
                part[i] += -v if odd(m&b) else v
        sig = tuple(-1 if odd(m&a) else 1 for a in needed)
        groups[sig].append((m,part))
    return groups


def evaluate(rows, signs, n):
    result = []
    for m,part in rows:
        acc = [0]*n
        for j,s in enumerate(signs):
            for i in range(n):
                acc[i] += s*part[n*j+i]
        result.append((m,tuple(v%83 for v in acc)))
    return result


def join(k, xs, cc, targets, alt):
    n = len(xs)
    h = k//2
    left,right = split_terms(xs,cc,h,alt)
    a = half(h,left,sorted({key[0] for key in right}),n)
    b = half(k-h,right,sorted({key[0] for key in left}),n)
    hits = [[] for _ in targets]
    for sig_a,rows_a in a.items():
        for sig_b,rows_b in b.items():
            lookup = defaultdict(list)
            for u,vec in evaluate(rows_a,sig_b,n):
                lookup[vec].append(u)
            for v,vec in evaluate(rows_b,sig_a,n):
                for out,target in zip(hits,targets):
                    need = tuple((x-y)%83 for x,y in zip(target,vec))
                    out.extend(u | (v<<h) for u in lookup.get(need,()) if u or v)
    return hits


def validate():
    # Irregular, non-palindromic inputs. Use planted checks for every mode.
    ws = [[26,26,t] for t in (11,15,19,23,9,10,16,24,17)]
    xs = [[(i*i+17*i+31*p+2)%83 for i in range(sum(w)-2)] for p,w in enumerate(ws)]
    exhaustive = 0
    planted = 0
    for mode in modes():
        k = mode[0]
        cc = [columns(w,mode) for w in ws]
        mask = ((1<<k)-1) & 0x2d933b5
        pred = [direct(x,c,mask) for x,c in zip(xs,cc)]
        count = count_paths(k,cc)
        for s in range(3):
            tgt = tuple(row[s] for row in pred)
            bad = tgt[:-1]+((tgt[-1]+1)%83,)
            if not s:
                assert tgt in count
                assert tuple(direct(x,c,mask)[0] for x,c in zip(xs,cc)) != bad
            else:
                good,wrong = join(k,xs,cc,[tgt,bad],s==2)
                assert mask in good and mask not in wrong
            planted += 1
        if k <= 10:
            stats = [tuple(zip(*(direct(x,c,m) for x,c in zip(xs,cc))))
                     for m in range(1<<k)]
            assert Counter(row[0] for row in stats) == {a:b[0] for a,b in count.items()}
            for s in (1,2):
                goals = [stats[m][s][:2] for m in (1,mask,(1<<k)-1)]
                hits = join(k,xs[:2],cc[:2],goals,s==2)
                for g,hit in zip(goals,hits):
                    assert sorted(hit) == [m for m,row in enumerate(stats) if m and row[s][:2]==g]
            exhaustive += len(stats)
    return dict(plants=planted,brute_masks_including_empty=exhaustive)


def run():
    start = time.perf_counter()
    report = validate()
    print(report,flush=True)
    mid = time.perf_counter()
    panels,chart,xs,ws,heads = load()
    assert physical(panels,chart) == (xs,ws,heads)
    goals = list(zip(*heads))
    records = []
    for mode in modes():
        k = mode[0]
        cc = [columns(w,mode) for w in ws]
        record = {"mode": mode}
        states = count_paths(k,cc[:6])
        record["count6"] = [states.get(g[:6],(0,None))[0] for g in goals]
        if any(record["count6"]):
            full = count_paths(k,cc)
            record["count9"] = [full.get(g,(0,None)) for g in goals]
        for s,name in enumerate(("sum","alt"),1):
            hits = join(k,xs[:4],cc[:4],[g[:4] for g in goals],s==2)
            record[name] = []
            for g,candidates in zip(goals,hits):
                assert len(candidates) == len(set(candidates))
                assert all(all(direct(xs[i],cc[i],m)[s] == g[i] for i in range(4))
                           for m in candidates)
                six = sorted(m for m in candidates if all(
                    direct(xs[i],cc[i],m)[s] == g[i] for i in range(4,6)))
                nine = [m for m in six if all(direct(xs[i],cc[i],m)[s] == g[i]
                                               for i in range(6,9))]
                record[name].append([len(candidates),six,nine])
        records.append(record)
    report.update(records=records,masks=sum((1<<m[0])-1 for m in modes()),
                  validation_seconds=mid-start,eye_seconds=time.perf_counter()-mid)
    (OUT/"subsets.json").write_text(json.dumps(report,indent=1)+"\n")
    print({k:v for k,v in report.items() if k != "records"})
    print([r for r in records if any(r["count6"]) or any(row[1] for row in r["sum"]+r["alt"])][:5])


if __name__ == "__main__":
    run()
