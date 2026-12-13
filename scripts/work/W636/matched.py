"""Descriptive opening and atlas controls."""
from collections import Counter
import json
from time import perf_counter
from run636 import ROOT, prior, eyes, save, rng, lists
from schedule import build, hit, replay, schedule, certify, popcount
from regular import menu
from wheels import graph


def masks():
    names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    fixed = [set() for name in names]
    rows = json.loads((ROOT/'results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
    assert len(rows)==18
    for row in rows:
        for name,(i,j) in zip(row['bodies'],row['coordinates']):
            fixed[names.index(name)].update(range(i,j))
    assert sum(map(len,fixed))==363
    return [s | set(range(24)) for s in fixed]


def sample(panel, fixed, rand):
    free = [i for i in range(len(panel)) if i not in fixed]
    work = panel.copy()
    while True:
        for j,k in zip(free,rand.sample(free,len(free))):
            work[j] = panel[k]
        if all(a != b for a,b in zip(work,work[1:])):
            assert all(panel[i] == work[i] for i in fixed)
            return work


def assess(packet,t,ordered):
    cs = build(packet,t,True)
    sol = hit(cs)[0]
    k = popcount(sol)
    certify(cs,k)
    assert not replay(packet,t,schedule(sol,9,True))
    # Ascending costs. First passing count minimizes over the whole menu.
    reg = next(m for m in ordered if all(m & c for c in cs))
    assert not replay(packet,t,schedule(reg,9,True))
    return k,popcount(reg),sum(graph(r) is not None for r in lists(packet,t))


def main():
    start = perf_counter()
    packet = eyes()
    fixed = masks()
    samplers = [prior.EulerSampler(p[23:]) for p in packet]
    menus = [sorted({m for _,_,m in menu(t)},key=lambda m:(popcount(m),m)) for t in (0,1)]
    for arm in ('E24','M'):
        out = []
        for i in range(999):
            rand = rng(arm,i)
            if arm == 'M':
                null = [sample(p,f,rand) for p,f in zip(packet,fixed)]
            else:
                null = [p[:23]+s.draw(rand) for p,s in zip(packet,samplers)]
                for old,new in zip(packet,null):
                    assert Counter(zip(old,old[1:])) == Counter(zip(new,new[1:]))
            prior.check_wire(null)
            assert all(a[:24]==b[:24] for a,b in zip(packet,null))
            out.append([assess(null,t,menus[t]) for t in (0,1)])
        for t in (0,1):
            print(arm,t,[(min(v),sorted(v)[499],max(v),sum(x<=y for x in v))
                         for v,y in zip(zip(*(pair[t] for pair in out)),(4,6,37-t))])
        save('matched'+arm,out)
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
