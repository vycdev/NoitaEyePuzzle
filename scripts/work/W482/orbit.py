"""Count and witness the pointwise-fixing conjugacy ambiguity."""
from collections import Counter
from itertools import permutations, combinations
from math import factorial
from random import Random
from tree import OUT, save, flatten, decode, inverse, audit, replay, perf_counter
from evaluate import revealed


def count(base, fixed):
    seen = set()
    sizes = Counter()
    for start in range(len(base)):
        if start in seen:
            continue
        cycle = set()
        x = start
        while x not in cycle:
            cycle.add(x)
            x = base[x]
        seen.update(cycle)
        if fixed.isdisjoint(cycle):
            sizes[len(cycle)] += 1
    central = 1
    for length, n in sizes.items():
        central *= length**n * factorial(n)
    return factorial(len(base)-len(fixed)) // central, central


def transform(base, free, order):
    s = list(range(len(base)))
    for a,b in zip(free,order):
        s[a] = b
    return tuple(s[base[k]] for k in inverse(s)), s


def small():
    n = 0
    for b in permutations(range(5)):
        for k in range(5):
            for free in combinations(range(1,5),k):
                images = {transform(b,free,p)[0] for p in permutations(free)}
                assert len(images) == count(b,set(range(5))-set(free))[0]
                n += 1
    return n


def run():
    t = perf_counter()
    checks = small()
    results = []
    for i,(p, _, key) in enumerate(revealed()):
        rng = Random(482900+i)
        b = p['menu'][key['index']]
        reset = p['reset']
        readers = [[h]+[key['bank']['ABCDEFGHIJKLMNOPQRSTUVWXYZ '.index(c)] for c in word]
                   for h,word in zip(key['heads'],key['words'])]
        record = dict(rune=p['rune'])
        for name, length in [('tree',26),('full',999)]:
            rows = [r[:length] for r in readers]
            # Forward execution, with indexing from the reset versus materializing each deck.
            from tree import w
            wires = [w.emit_trace(b,reset,r) for r in rows]
            assert [x[:26] for x in wires] == p['wires']
            pinned = {0} | {reset.index(x) for x in flatten(wires)}
            fixed = pinned.union(flatten(rows))
            total, central = count(b,pinned)
            same, central_fixed = count(b,fixed)
            assert central == central_fixed
            rec = dict(all=total, same=same, changed=total-same, stabilizer=central,
                       free=len(b)-len(pinned), free_same=len(b)-len(fixed))
            for label, pins in [('all',pinned),('same',fixed)]:
                free = sorted(set(range(len(b)))-pins)
                orders = permutations(free) if len(free)<5 else (
                    rng.sample(free,len(free)) for _ in range(32))
                actual = Counter()
                for order in orders:
                    new, s = transform(b,free,order)
                    predicted = [[s[r] for r in row] for row in rows]
                    assert decode(new,reset,[x[:26] for x in wires]) == [x[:26] for x in predicted]
                    audit(new,reset,wires,predicted)
                    replay(new,reset,wires,predicted)
                    assert new.index(0) not in {s[x] for x in key['bank']}
                    assert label != 'same' or predicted == rows
                    actual['tested'] += 1
                    actual['different'] += list(new)!=b
                    actual['changed'] += predicted!=rows
                    if list(new)!=b and 'witness_'+label not in rec:
                        rec['witness_'+label] = order
                rec['sample_'+label] = actual
            record[name] = rec
        results.append(record)
        print(p['rune'],*(record['tree'][k] for k in ('free','free_same','stabilizer','all','same')),record['full']['all'])
    save(OUT/'orbit.json',dict(records=results, small=checks, seconds=perf_counter()-t))


if __name__ == '__main__':
    run()
