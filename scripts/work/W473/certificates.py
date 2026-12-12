"""Finite contradictions for any fixed mandatory intervening sign."""
from collections import Counter
import itertools as it
import time
import json
import header as h


def minimum(sets, universe):
    # Enumerate in size and lexicographic order, including ties.
    for n in range(1,len(sets)+1):
        hits = [idx for idx in it.combinations(range(len(sets)),n)
                if not universe.intersection(*(sets[i] for i in idx))]
        if hits:
            return dict(size=n,ties=len(hits),indices=hits[0])
    return None


def analyze(rows, a):
    symbols = set(it.chain.from_iterable(rows)) - {a}
    gaps = []
    per_panel = []
    totals = []
    for p,r in zip(h.P, rows):
        counts = Counter(r)
        totals.append({x for x in symbols if 0 <= counts[a]-counts[x] <= 1})
        per_panel.append({x for x in symbols if not h.first_fail([r],a,x)})
        prefix = [Counter()]
        for x in r:
            prefix.append(prefix[-1].copy())
            prefix[-1][x] += 1
        sites = [i for i,x in enumerate(r) if x == a]
        for lo,hi in zip(sites,sites[1:]):
            direct = Counter(r[lo+1:hi])
            assert direct == prefix[hi]-prefix[lo+1]
            gaps.append(dict(panel=p,lo=lo,hi=hi,once=sorted(x for x,n in direct.items() if n==1),
                             present=sorted(direct)))
    out = dict(gaps=gaps)
    for name,sets in [('total',totals),('ordered',per_panel)]+[
            (field,[set(g[field]) for g in gaps]) for field in ('once','present')]:
        survive = symbols.intersection(*sets)
        cert = minimum(sets,symbols) if not survive else None
        if cert:
            # Replay by candidate rather than by set, including the empty core.
            for x in symbols:
                if name in ('total','ordered'):
                    valid = []
                    for i in cert['indices']:
                        projected = [t for t in rows[i] if t in (a,x)]
                        if name == 'total':
                            valid.append(projected.count(a) in (projected.count(x),projected.count(x)+1))
                        else:
                            valid.append(all(t == (a,x)[j%2] for j,t in enumerate(projected)))
                else:
                    valid = []
                    for i in cert['indices']:
                        gap = gaps[i]
                        r = rows[h.P.index(gap['panel'])]
                        n = sum(gap['lo']<j<gap['hi'] and t==x for j,t in enumerate(r))
                        valid.append(n==1 if name=='once' else n>=1)
                assert not all(valid)
        out[name] = dict(surviving=sorted(survive),certificate=cert,
                         panel_counts=[len(s) for s in sets])
    return out


def controls():
    tested = 0
    for a in h.HEAD:
        for size in range(2,11):
            cycle = [a]+list(range(100,99+size))
            for phase in range(size):
                r = (cycle*6)[phase:phase+size*5]
                q = [x for i,t in enumerate(r) for x in (t,200+i)]
                expect = sorted(cycle[1:])
                test = analyze([q],a)
                assert test['once']['surviving'] == test['present']['surviving'] == expect
                del q[q.index(a)+2]
                test = analyze([q],a)
                assert test['once']['surviving'] == test['present']['surviving'] == expect[1:]
                tested += 1
    return tested


def main():
    start = time.perf_counter()
    n = controls()
    rows,_,_ = h.inputs()
    out = {a:analyze(rows,a) for a in h.HEAD}
    for a,v in out.items():
        print(a,{k:s for k,s in v.items() if k != 'gaps'})
        for k in ('once','present'):
            if v[k]['certificate']:
                print(k,[(v['gaps'][i]['panel'],v['gaps'][i]['lo'],v['gaps'][i]['hi'])
                         for i in v[k]['certificate']['indices']])
    out.update(controls=n,seconds=time.perf_counter()-start)
    (h.OUT/'certificates.json').write_text(json.dumps(out,indent=1)+'\n')
    print(n,out['seconds'])


if __name__ == '__main__':
    main()
