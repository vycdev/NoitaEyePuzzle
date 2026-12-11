"""Geometry controls. Each physical coordinate has exactly one value."""
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
from statistics import mean

import screen as sc
from replay import position_law, tail, convolution


def components(rr):
    groups = {site:{site} for row in rr for site in row.edge}
    for r in rr:
        group = groups[r.a] | groups[r.b]
        for site in group:
            groups[site] = group
    return sorted({tuple(sorted(g)) for g in groups.values()})


def force(train,test,wide):
    chosen = []
    used = set()
    for r in train:
        if used.isdisjoint(r.edge):
            chosen.append(r)
            used.update(r.edge)
            if len(chosen)==5:
                break
    for triple in combinations(test,3):
        if len(set(p for r in triple for p in r.edge))!=6:
            continue
        if len({r.b[0] for r in triple})==(3 if wide else 1) and len({r.w for r in triple})>=2:
            return chosen+list(triple)
    raise AssertionError


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    geometry = layouts['repaired']
    data = sc.rows(v,geometry)
    edges = sc.unique(data)
    train,test = sc.split(data,True)
    early = components([r for r in edges if not r.last])
    full = components(edges)
    out = {}
    for a,mode in enumerate(('end','wide','one_panel','iid','independent_edits')):
        rng = Random(455500+a)
        events = Counter()
        measures = []
        fixed = force(train,test,mode=='wide') if mode in ('wide','one_panel') else []
        for i in range(128):
            values = {site:rng.randrange(2 if fixed else 0,83) for site in v}
            for r in fixed:
                values[r.a],values[r.b] = 0,1
            if mode in ('end','independent_edits'):
                for group in (early if mode=='end' else full):
                    z = values[group[0]]
                    for site in group[1:]:
                        values[site] = ((z+rng.randrange(1,83))%83 if mode!='end' and rng.random()<.25 else z)
            rr = sc.rows(values,geometry)
            groups = sc.bins(values)
            report = sc.analyze(rr,True,groups,456000+a*1000+i*4)
            end,tr = report['end'],report['transfer']
            assert 'undefined' not in tr
            x,y,_ = tr['train']['top'][0]
            panel = tr['panel']
            pred = tr['forecasts']
            early_rate,late_rate = [d/n for d,n in report['positions']]
            exact = tail(position_law(report['by_window']),end['observed'])
            pool = next(g for g in groups if y in g)
            law = convolution([Counter(sum(r.y==z and r.b[0]==b for r in pred) for z in pool)
                               for b in sorted({r.b[0] for r in pred})])
            p = tail(law,panel['observed'])
            measures.append([early_rate,late_rate,panel['observed'],float(exact),float(p)])
            events.update(dict(end=end['detected'],transfer=tr['detected'],support=bool(tr['witness']),
                               end_exact=(exact<=.025 and late_rate>early_rate),
                               transfer_exact=bool(p<=.025 and tr['witness']),
                               shared=bool(tr['shared']['adjusted']<=.05 and tr['witness']),
                               learned01=(x,y)==(0,1)))
        out[mode] = dict(events=dict(events),n=len(measures),means=list(map(mean,zip(*measures))),
                         forced_sites=[(r.w,r.k,r.a,r.b) for r in fixed])
        print(mode,events,out[mode]['means'],flush=True)
    sc.save('plants.json',out,start)


if __name__=='__main__':
    main()
