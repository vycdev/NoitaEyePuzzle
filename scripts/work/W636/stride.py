"""One slot per neighbor with panel-dependent constant steps."""
from itertools import chain, product, permutations, combinations_with_replacement
from math import gcd
from time import perf_counter
from run636 import eyes, lists, save


def strides(d, unit):
    return [s for s in range(d) if not unit or gcd(s,d)==1]


def solve(rows,unit):
    labels = sorted(set(chain.from_iterable(rows)))
    d = len(labels)
    if not d:
        return [],[]
    options = []
    for row in rows:
        if len(row) < (2 if unit else 3):
            continue
        choices = []
        for s in strides(d,unit):
            rel = {x:i*s%d for i,x in enumerate(row)}
            if len(set(rel.values())) != len(rel) or any(rel[x]!=i*s%d for i,x in enumerate(row)):
                continue
            for t in range(d):
                choices.append({x:(v+t)%d for x,v in rel.items()})
        options.append(choices)
    if not all(options):
        return None

    def visit(pending,pos):
        if not pending:
            return pos
        choices = min(pending,key=lambda c:(len(c),-len(c[0])))
        for a in choices:
            if not pos and next(iter(a.values())) != 0:
                continue
            merged = {**pos,**a}
            occupied = {v:x for x,v in merged.items()}
            rest = []
            for group in pending:
                if group is choices:
                    continue
                new = [b for b in group if all(merged.get(x,v)==v and occupied.get(v,x)==x
                                               for x,v in b.items())]
                if not new:
                    break
                rest.append(new)
            else:
                result = visit(rest,merged)
                if result is not None:
                    return result
        return None

    pos = visit(options,{})
    if pos is None:
        return None
    available = sorted(set(range(d))-set(pos.values()))
    for v in labels:
        if v not in pos:
            pos[v] = available.pop()
    word = sorted(labels,key=pos.get)
    params = []
    for r in rows:
        phase = pos[r[0]] if r else 0
        step = (pos[r[1]]-phase)%d if len(r)>=2 else 1%d
        assert step in strides(d,unit)
        assert all(word[(phase+i*step)%d]==x for i,x in enumerate(r))
        params.append((phase,step))
    return word,params


def differences(rows,unit):
    d = len(set(chain.from_iterable(rows)))
    pairs = {(a,b) for r in rows for a,b in zip(r,r[1:])} if unit else set()
    triples = {(a,b,c) for r in rows for a,b,c in zip(r,r[1:],r[2:])}
    constraints = sorted(triples)+sorted(pairs)
    if d>1 and any(x==y for x,y in pairs):
        return False
    if any((x==y)!=(y==z) for x,y,z in triples):
        return False
    pending = set(chain.from_iterable(constraints))

    def visit(pos):
        if len(set(pos.values())) < len(pos):
            return False
        for edge in constraints:
            if all(v in pos for v in edge):
                a,b = map(pos.get,edge[:2])
                if len(edge)==2:
                    if gcd(b-a,d)!=1:
                        return False
                elif (pos[edge[-1]]+a-2*b)%d:
                    return False
        todo = pending-pos.keys()
        if not todo:
            return True
        def weight(x):
            return sum(10**sum(y in pos for y in edge) for edge in constraints if x in edge)
        x = max(sorted(todo),key=weight)
        domain = set(range(d))-set(pos.values()) if pos else {0}
        for a,b,c in triples:
            if x == c and a in pos and b in pos:
                domain &= {(2*pos[b]-pos[a])%d}
            if x == a and b in pos and c in pos:
                domain &= {(2*pos[b]-pos[c])%d}
        for y in sorted(domain):
            if visit({**pos,x:y}):
                return True
        return False

    return visit({})


def brute(rows,unit):
    labels = set(chain.from_iterable(rows))
    d = len(labels)
    return not d or any(all(any(all(w[(s*i+t)%d]==x for i,x in enumerate(r))
                                for s in strides(d,unit) for t in range(d))
                            for r in rows) for w in permutations(labels))


def main():
    start = perf_counter()
    for q,limit in [(2,3),(3,2)]:
        universe = [r for l in range(limit+1) for r in product(range(q),repeat=l)]
        for rows in combinations_with_replacement(universe,3):
            for unit in (True,False):
                assert bool(solve(rows,unit)) == differences(rows,unit) == brute(rows,unit)
    for t in (0,1):
        output = {}
        for unit in (True,False):
            witnesses = []
            universal = []
            for x,rows in enumerate(lists(eyes(),t)):
                ans = solve(rows,unit)
                assert bool(ans)==differences(rows,unit)
                witnesses.append(ans)
                if any(len(set(r))>1 and any(a==b for a,b in zip(r,r[1:])) for r in rows):
                    assert ans is None
                    universal.append(x)
            print(t,unit,[i for i,w in enumerate(witnesses) if not w],universal)
            output['units' if unit else 'all'] = witnesses
        save('stride'+str(t),output)
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
