"""Finite sensitivity to terminal edits when registration requires an isomorphism."""
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter
import screen as sc
from work.W086.replay import physical_panels


def conflicts(rr):
    return [(a.edge,b.edge) for a,b in combinations(rr,2) if (a.x==b.x)!=(a.y==b.y)]


def bounds(rr):
    early = sc.unique([r for r in rr if not r.last])
    taken = {r.edge for r in early}
    late = [r for r in sc.unique(rr) if r.edge not in taken]
    all_bad = conflicts(early+late)
    early_bad = conflicts(early)
    result = dict(early=len(early),late=len(late),conflicts=all_bad,early_conflicts=early_bad)
    if early_bad:
        return result
    forward = {r.x:r.y for r in early}
    inverse = {r.y:r.x for r in early}
    forced = [r for r in late if r.x in forward or r.y in inverse]
    same = [r for r in forced if forward.get(r.x)==r.y]
    free = [r for r in late if r not in forced]
    result.update(forced_same=len(same),forced_edit=len(forced)-len(same),
                  free_sites=len(free),free_classes=len({r.x for r in free}))
    if not all_bad:
        # Even one unexposed target name suffices to move a single free class.
        # With >=2 free classes a rotation moves all. Any partially specified
        # injection completes to a permutation on the unused names.
        assert len(forward)+len({r.x for r in free})<83
        assert len(free)==sum(r.x not in forward for r in late)
    return result


def pattern(seq):
    index = {}
    return [index.setdefault(x,k) for k,x in enumerate(seq)]


def substitutions(values,layout,physical):
    legs = defaultdict(list)
    roles = defaultdict(set)
    bins = {x:set(g) for g in sc.bins(values) for x in g}
    for w,(i,s,j,t,n) in enumerate(layout,1):
        for panel,base in [(i,s),(j,t)]:
            seq = physical[panel][base:base+n]
            for k in range(n):
                legs[panel,base+k].append((w,k,seq,pattern(seq)))
                if panel==j:
                    roles[panel,base+k].add('late' if 4*(k+1)>3*n else 'early')
    report = defaultdict(Counter)
    examples = {}
    for site,sides in sorted(roles.items()):
        panel,k = site
        seq = physical[panel]
        old = values[site]
        assert old==seq[k]
        forbidden = set(seq[k-1:k+2])
        group = 'both' if len(sides)>1 else next(iter(sides))
        record = report[group]
        record['sites']+=1
        viable = set(range(83))-forbidden
        for w,index,local,original in legs[site]:
            if local.count(old)>1:
                viable.clear()
            viable.difference_update(local)
        record['viable_sites']+=bool(viable)
        record['viable_sites_in_bin']+=bool(viable&bins[old])
        for new in sorted(set(range(83))-forbidden):
            bad = []
            for w,index,local,original in legs[site]:
                changed = local[:index]+[new]+local[index+1:]
                if pattern(changed)!=original:
                    bad.append(w)
            assert (not bad)==(new in viable)
            record['legal']+=1
            record['retained']+=not bad
            if new in bins[old]:
                record['legal_in_bin']+=1
                record['retained_in_bin']+=not bad
            examples.setdefault(group+('_lost' if bad else '_kept'),dict(site=site,old=old,new=new,lost=bad))
    return dict(by_group={k:dict(c) for k,c in report.items()},examples=examples)


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    physical = [[r[-1] for r in p[1:]] for p in physical_panels().values()]
    result = {}
    for tag,layout in layouts.items():
        rr = sc.rows(v,layout)
        one = [bounds([r for r in rr if r.w==w]) for w in range(1,19)]
        charts = defaultdict(list)
        for r in rr:
            charts[r.a[0],r.b[0],r.b[1]-r.a[1]].append(r)
        grouped = [dict(chart=c,**bounds(rows)) for c,rows in charts.items()]
        for level,data in [('occurrences',one),('charts',grouped)]:
            print(tag,level,{k:sum(r.get(k,0) for r in data) for k in
                             ('early','late','forced_same','forced_edit','free_sites','free_classes')})
            for r in data:
                if r['conflicts']:
                    print(r)
        assert not any(d['conflicts'] for d in one)
        assert tag!='repaired' or not any(d['conflicts'] for d in grouped)
        # Recount exposed late edges by physical rows under the independent
        # boundary convention "any early use wins".
        raw = defaultdict(dict)
        for i,s,j,t,n in layout:
            for k in range(n):
                early = 4*(k+1)<=3*n
                pool = raw[i,j,t-s]
                pool[s+k] = early or pool.get(s+k,False)
        for d in grouped:
            i,j,delta = d['chart']
            pool = raw[i,j,delta]
            if d['conflicts']:
                continue
            early = [q for q in pool if pool[q]]
            anchored = [p for p in pool if not pool[p] and any(
                physical[i][p]==physical[i][q] and physical[j][p+delta]==physical[j][q+delta] for q in early)]
            assert d['forced_same']==len(anchored) and d['free_sites']==len(pool)-len(early)-len(anchored)
        sensitivity = substitutions(v,layout,physical)
        print(tag,sensitivity)
        result[tag]=dict(windows=one,alignments=grouped,sensitivity=sensitivity)
    sc.save('censor.json',result,start)


if __name__=='__main__':
    main()
