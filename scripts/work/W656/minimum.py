from time import process_time as cpu
from collections import Counter
import sys
from pack import rows, search, verify, save, rng
sys.path.insert(0,'scripts/work/W634')
from run import load


def strict(bank):
    assert all(len(set(column))==len(bank) for column in zip(*bank))


def fill(groups,rand):
    """Complete each row without repeating any arc, including loops."""
    used = [set() for _ in range(83)]
    for p in rows(groups,83,False):
        for u,v in enumerate(p):
            if u!=v:
                assert v not in used[u]
                used[u].add(v)
    for group in groups:
        free = set(range(83))-{x for t in group for x in t}
        for attempt in range(300):
            pool = list(free)
            rand.shuffle(pool)
            fixed = [v for v in pool if v not in used[v]][:2]
            if len(fixed)<2:
                return False
            pool = [v for v in pool if v not in fixed]
            add = []
            while pool:
                x = pool.pop()
                pair = next(((y,z) for y in pool if y not in used[x]
                             for z in pool if z!=y and z not in used[y] and x not in used[z]),None)
                if pair is None:
                    break
                y,z = pair
                pool.remove(y)
                pool.remove(z)
                add.append((x,y,z))
            if not pool:
                for x,y,z in add:
                    used[x].add(y)
                    used[y].add(z)
                    used[z].add(x)
                for x in fixed:
                    used[x].add(x)
                group.extend(add)
                break
        else:
            return False
    return True


def main():
    start = cpu()
    packet = load()
    arcs = [set((a,b) for p in packet for a,b in zip(p[t:],p[t+1:])) for t in (0,1)]
    bounds = [[Counter(e[j] for e in sorted(a)).most_common(1)[0] for j in (0,1)] for a in arcs]
    assert all(max(x[1] for x in b)==19 for b in bounds)
    basic = search(arcs[0],83,19,start+900,True,rng('floor',0))
    assert basic
    for f in (False,True):
        verify(rows(basic,83,f),arcs[0],83,19,f)
    # Opposite rotations on 81 sites, with fixed pairs made disjoint
    # by moving the second row's two fixed sites into the first triple.
    plant = [list(zip(*[iter(range(81))]*3)),[(81,82,2)]+[(x,x+2,x+1) for x in range(3,81,3)]]
    p = rows(plant,83,True)
    verify(p,[],83,2,True)
    strict(p)
    try:
        strict(p+p[:1])
    except AssertionError:
        pass
    else:
        raise AssertionError
    for i in range(256):
        rand = rng('strict',i)
        seed = search(arcs[0],83,19,start+900,True,rand,True)
        if seed:
            proof = seed+[[] for _ in range(11)]
            if fill(proof,rand):
                break
    else:
        raise RuntimeError('unresolved')
    p = rows(proof,83,True)
    strict(p)
    for k in range(19,31):
        for a in arcs:
            verify(p[:k],a,83,k,True)
    summary = dict(bounds=bounds,attempt=i,cpu=cpu()-start)
    print(summary)
    save('minimum',dict(summary,basic=basic,strict=p))


if __name__=='__main__':
    main()
