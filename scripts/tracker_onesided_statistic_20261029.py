"""Three pre-plant frozen statistics; no detector, input access, or fitted key."""
from fractions import Fraction
from tracker_cyclic_statistic_20261029 import violation, statistic as original_V


def tail_maps(passages, bodies, minimum=0):
    return [dict((bodies[h['i']][h['start'] + t],
                  bodies[h['j']][h['other_start'] + t])
                 for t in range(8, h['length']))
            for h in passages if h['length'] - 8 >= minimum]


def shared_pairs(maps):
    return sum(any(f[x] == g[x] and f[x] != x for x in f.keys() & g.keys())
               for i, f in enumerate(maps) for g in maps[i + 1:])


def score(passages, bodies, which):
    if which == 'S1':
        return original_V(passages, bodies)
    if which == 'S2':
        maps = tail_maps(passages, bodies)
        denominator = shared_pairs(maps)
        return Fraction(violation(maps), denominator) if denominator else Fraction(0)
    if which == 'S3':
        return violation(tail_maps(passages, bodies, minimum=20))
    raise ValueError(which)


def supplied_purity(passages, bodies, lab):
    """Each tail is checked against the SAME supplied-key cycle lab[x]->lab[x+1]."""
    inverse = {y: x for x, y in enumerate(lab)}
    maps = tail_maps(passages, bodies, minimum=20)
    pure = sum(len({(inverse[y] - inverse[x]) % 83 for x, y in f.items()}) <= 1
               for f in maps)
    return {'pure': pure, 'eligible': len(maps),
            'fraction': pure / len(maps) if maps else None}


def extends_one_cycle_power(f):
    """Prime83: identity restriction, or directed paths extendable to an83cycle.

    A nonzero power is itself an83cycle: no fixed point or shorter closed cycle
    is permitted. This is an exact SINGLE-map test, not a common-cycle claim.
    """
    if len(set(f.values())) != len(f):
        return False
    if all(x == y for x, y in f.items()):
        return True
    if any(x == y for x, y in f.items()):
        return False
    for start in f:
        seen = set()
        x = start
        while x in f and x not in seen:
            seen.add(x)
            x = f[x]
        if x in seen and len(seen) != 83:
            return False
    return True


def intrinsic_purity(passages, bodies):
    maps = tail_maps(passages, bodies, minimum=20)
    pure = sum(extends_one_cycle_power(f) for f in maps)
    return {'pure': pure, 'eligible': len(maps),
            'fraction': pure / len(maps) if maps else None}
