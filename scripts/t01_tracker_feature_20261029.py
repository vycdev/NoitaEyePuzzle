"""One deterministic feature: contradictions between maps sharing an arrow.

Powers of a common prime cycle that share one arrow are the same power.
Discard the first eight positions of every canonical detected passage (the
voice overwrite time for a run of ordinary notes). Count disagreeing common
domain arrows, once per unordered map pair, only when the pair also shares
a nonidentity arrow. Spaces and accidental passages can violate the premise;
this is a probabilistic discriminant, not a universal model invariant.
"""
def feature(passages,S):
    maps=[dict((S[h['i']][h['start']+t],S[h['j']][h['other_start']+t])
               for t in range(8,h['length'])) for h in passages]
    total=0
    for i,a in enumerate(maps):
        for b in maps[i+1:]:
            common=a.keys() & b.keys()
            if any(a[x]==b[x] and a[x]!=x for x in common):
                total+=sum(a[x]!=b[x] for x in common)
    return total
