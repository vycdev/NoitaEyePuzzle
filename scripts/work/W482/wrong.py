"""Count all legal base supports of swapped suffix occurrences under the trajectory oracle."""
from overlap import planted, count_overlap, Limit
from cycles import enumerate_bases, verify, Cap
from graph import components, trajectory, equations
from tree import OUT, w, swaps, load, save, perf_counter
from evaluate import revealed


def contradiction(loc,g):
    return (len(set(loc.values()))<len(loc) or
            (g and len({x%g for x in loc.values()})<len(loc)))


def run():
    t = perf_counter()
    results = []
    for (p,lists,key),positive in zip(revealed(),load(OUT/'overlap.json')['records']):
        b = p['menu'][key['index']]
        path = trajectory(b,26)
        rows = [[h]+[key['bank'][w.LETTERS.index(c)] for c in word[:25]]
                for h,word in zip(key['heads'],key['words'])]
        variants = swaps(bytes(p['classes']),p['depths'])
        assert len(variants)==lists['variants'][1]
        record = dict(rune=p['rune'],variants=len(variants), structural=0, packed=0,
                      escapes=[], caps=[])
        if p['rune']=='XLIII':
            total,alt,states = enumerate_bases(equations(p,path),83,27,prune=True)
            assert total == positive['total']
            verify(p,alt,path,27)
            record.update(positive_witness=alt, positive_states=states, positive_total=total)
        for c,edits in variants.items():
            q = dict(p,classes=c)
            groups = equations(q,path)
            other = planted(b,rows,c)
            bad = any(contradiction(loc,g) for loc,g,m in components(groups))
            assert bad==any(contradiction(loc,g) for loc,m,g in other)
            if bad:
                record['structural'] += 1
                continue
            try:
                hist,_ = count_overlap(83,other)
                total = sum(v for e,v in hist.items() if e+len(set(c))<=27)
                if not total:
                    record['packed'] += 1
                    continue
                second,alt,states = enumerate_bases(groups,83,27,prune=True)
                assert total==second
                verify(q,alt,path,27)
                record['escapes'].append(dict(edits=edits,total=total,witness=alt,states=states))
            except (Cap,Limit):
                record['caps'].append(edits)
        print(p['rune'],record['structural'],record['packed'],len(record['escapes']),len(record['caps']),flush=True)
        results.append(record)
    save(OUT/'wrong.json',dict(records=results,seconds=perf_counter()-t))


if __name__ == '__main__':
    run()
