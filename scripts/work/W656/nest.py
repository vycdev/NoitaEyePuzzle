"""Attain the mixed bound once, then append the unpaired inverses."""
from mix import pack, select, stars, load, rng, cpu, verify, rows, save, search
from collections import Counter


def enrich(groups,arcs,rand):
    rem = set(arcs)
    for group in groups:
        for tri in group:
            rem -= {(u,v) for u in tri for v in tri}
    for group in groups:
        free = set(range(83))-{x for t in group for x in t}
        while len(free)>=3:
            d = Counter(x for pair in rem for x in pair)
            x = max(sorted(free),key=lambda u:(d[u],rand.random()))
            free.remove(x)
            def value(a,b):
                return (int((a,b) in rem)+int((b,a) in rem))*(d[a]+d[b])
            y = max(sorted(free),key=lambda u:(value(x,u),d[u],rand.random()))
            free.remove(y)
            z = max(sorted(free),key=lambda u:(value(x,u)+value(y,u),d[u],rand.random()))
            free.remove(z)
            group.append((x,y,z))
            rem -= {(u,v) for u in (x,y,z) for v in (x,y,z)}
    return rem


def main():
    start = cpu()
    stars()
    arcs = {(x,y) for b in load() for x,y in zip(b,b[1:])}
    fails = Counter()
    for i in range(512):
        if cpu()-start>780:
            break
        rand = rng('nest',i)
        edges = select(arcs,3,13,rand,True)
        und = pack(edges,83,3,rand) if edges else None
        if not und:
            fails['pack']+=1
            continue
        rest = enrich(und,arcs,rand)
        single = search(rest,83,13,start+800,True,rand)
        if single is None:
            fails['single']+=1
            continue
        p = rows(und,83,True)
        s = rows(single,83,True)
        bank = p+[[row.index(i) for i in range(83)] for row in p]+s
        bank += [[row.index(i) for i in range(83)] for row in s]
        for k in range(19,33):
            verify(bank[:k],arcs,83,k,True)
        save('nest',dict(bank=bank,fails=fails,cpu=cpu()-start))
        print(i,fails,cpu()-start)
        return
    print('unresolved',fails,cpu()-start)


if __name__=='__main__':
    main()
