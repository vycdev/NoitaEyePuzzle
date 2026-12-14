"""Small fixed-deck certificates using only literal 5-position intervals."""
from collections import defaultdict, Counter
from itertools import product,combinations
import time
from inputs726 import eye, atlas, traces, dump, DROP
from trim import repair
from deletion import short
from verify_cover import inputs
from verify_bounds import passages,rank_streams


def candidates(y,tab):
    allowed = defaultdict(list)
    for k in range(1,19):
        for a,b in tab[k][4:]:
            allowed[a,b].append(k)
    cases = {}
    for path in short(sorted(allowed),'T'):
        if any(sum(r[a]-r[b] for a,b in path)%82==0 for r in y):
            continue
        options = [allowed.get((a,b),allowed.get((b,a))) for a,b in path]
        used = frozenset((i,c-s) for e in path for i,c in e for s in range(5))
        for source in product(*options):
            mask = sum(1<<(j-1) for j in set(source))
            key = len(path),mask.bit_count(),tuple(path),source
            idx = (mask,used)
            if idx not in cases or key<cases[idx]:
                cases[idx] = key
    return sorted((key,mask,sites) for (mask,sites),key in cases.items())


def compatible(cases):
    # Bit sets per row and per event. A complete triple requires pairwise
    # disjoint supports. Prefer the earliest available certificate.
    hit = defaultdict(int)
    for i,((_,_,path,ids),mask,used) in enumerate(cases):
        for q in set(ids)|used:
            hit[q] |= 1<<i
    def select(avail,acc):
        if len(acc)==3:
            return acc
        while avail:
            bit = avail & -avail
            i = bit.bit_length()-1
            avail ^= bit
            (_,_,path,ids),_,used = cases[i]
            small = avail
            for q in set(ids)|used:
                small &= ~hit[q]
            if small.bit_count()>=2-len(acc):
                ok = select(small,acc+[i])
                if ok:
                    return ok
        return None
    return select((1<<len(cases))-1,[])


def verify(selected,edges,traces):
    witnesses = []
    sites = []
    labels = []
    for path,ids in selected:
        points = set()
        totals = Counter()
        for ((i,c),(j,t)),k in zip(path,ids):
            totals[c] += 1
            totals[t] -= 1
            for h in range(5):
                a,b = (i,c-h),(j,t-h)
                assert (a,b) in edges[k] or (b,a) in edges[k]
                points.update((a,b))
        assert not any(totals.values())
        values = {tag:sum(r[a]-r[b] for a,b in path)%82 for tag,r in traces.items()}
        assert len(values)==12 and all(values.values())
        witnesses.append(dict(rows=ids,path=path,residues=values))
        assert all(g.isdisjoint(points) for g in sites)
        assert all(g.isdisjoint(ids) for g in labels)
        sites.append(points)
        labels.append(set(ids))
    for omitted in DROP:
        assert any(g.isdisjoint(omitted) for g in labels)
    positions = {a for pairs in edges.values() for e in pairs for a in e}
    n = 0
    for omit in combinations(positions,2):
        assert any(g.isdisjoint(omit) for g in sites)
        n += 1
    return dict(certificates=witnesses,covered_row_sets=len(DROP),covered_position_pairs=n)


def main():
    start = time.monotonic()
    raw = atlas()
    table = passages()
    del table[19]
    board,tail,pairs,trimmed = inputs()
    other = dict(rank_streams(board,tail))
    ranks = [{(i,t+z):v for i,row in enumerate(y) for t,v in enumerate(row)}
             for tag,z,y in traces(eye())]
    out = {}
    for key,tab in [('raw',raw),('repair',repair(raw))]:
        cases = candidates(ranks,tab)
        print(key,len(cases),flush=True)
        chosen = compatible(cases)
        if chosen is None:
            out[key] = dict(found=False,candidates=len(cases))
            continue
        selection = [cases[i][0][2:] for i in chosen]
        data = {k:table[k] & set(tab[k]) for k in table}
        assert set.union(*data.values())==(pairs if key=='raw' else trimmed)
        out[key] = verify(selection,data,other)
        out[key]['candidates'] = len(cases)
        print(selection,flush=True)
    dump('short_proof.json',dict(results=out,seconds=round(time.monotonic()-start,3)))


if __name__=='__main__':
    main()
