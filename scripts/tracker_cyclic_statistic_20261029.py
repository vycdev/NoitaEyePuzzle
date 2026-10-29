"""Pinned necessary-condition proxy for a common 83-cycle power embedding.

Canonical passage orientation only; discard first eight aligned positions.
For each unordered tail-map pair f,g, add (i) the number of disagreements
on their common domain IF they share a nonidentity arrow, and (ii) the
number of x for which both f(g(x)),g(f(x)) exist and differ. Sum without
normalization. This counts overlapping obstruction witnesses, not minimum
arrow deletions. Zero is necessary, not sufficient, for cyclic embedding.
"""


def violation(maps):
    total = 0
    for i, f in enumerate(maps):
        for g in maps[i + 1:]:
            common = f.keys() & g.keys()
            if any(f[x] == g[x] and f[x] != x for x in common):
                total += sum(f[x] != g[x] for x in common)
            total += sum(f[g[x]] != g[f[x]] for x in common
                         if g[x] in f and f[x] in g)
    return total


def statistic(passages, bodies):
    maps = [dict((bodies[h['i']][h['start'] + t],
                  bodies[h['j']][h['other_start'] + t])
                 for t in range(8, h['length'])) for h in passages]
    return violation(maps)
