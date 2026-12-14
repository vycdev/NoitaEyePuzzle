"""Recompute robust.tsv coverage from d+1 strings, including cached aliases.

No comparison algorithm, solver, or order optimization needed. All scopes
are sets of events that can be dropped while keeping all equations used.
"""
from collections import defaultdict
from itertools import combinations,combinations_with_replacement
import time
import csv
import json
from verify_bounds import labels,passages,OUT


def needed(colours):
    # List every endpoint used in any comparison, transitively or directly.
    sig = defaultdict(list)
    for i,c in colours:
        word = tuple(colours.get((i,v),(None,i,v)) for v in range(c-4,c+1))
        sig[word].append((i,c))
    eqs = {tuple(sorted(pair)) for group in sig.values() for pair in combinations(group,2)}
    touched = {(i,c-h) for e in eqs for i,c in e for h in range(5)}
    return sum(len(g)-1 for g in sig.values()),eqs,touched


def main():
    start = time.monotonic()
    tab = passages()
    del tab[19]
    raw = set().union(*tab.values())
    original = labels(raw)
    points = sorted(original)
    assert len(points)==363
    full = set(combinations_with_replacement(points,2))
    hits = set()
    proven = []
    cases = 0
    with (OUT/'robust.tsv').open() as f:
        for record in csv.DictReader(f,delimiter='\t'):
            ids = set(map(int,record['dropped'].split(',')))
            if record['kind']=='sites':
                remaining = {a:original[a] for i,a in enumerate(points) if i not in ids}
                n,eqs,support = needed(remaining)
                assert support<=remaining.keys()
                assert int(record['rows'])==n
                hits.update(combinations_with_replacement(sorted(set(points)-support),2))
                cases += 1
            else:
                edges = set().union(*(v for i,v in tab.items() if i not in ids))
                n,eqs,support = needed(labels(edges))
                assert int(record['rows'])==n
                proven.append(eqs)
                hits.update(combinations_with_replacement(sorted(set(points)-support),2))
    masks = []
    for size in (1,2):
        for x in combinations(range(1,19),size):
            remain = set().union(*(v for i,v in tab.items() if i not in x))
            _,eqs,_ = needed(labels(remain))
            if any(p<=eqs for p in proven):
                masks.append(x)
    data = dict(row_certificates=len(proven),site_certificates=cases,
                rows_covered=len(masks),singles=sum(a==b for a,b in hits),
                doubles=sum(a!=b for a,b in hits),uncovered=len(full-hits),
                seconds=round(time.monotonic()-start,3))
    print(data)
    assert hits==full and len(masks)==171
    (OUT/'coverage.json').write_text(json.dumps(data,sort_keys=True,indent=1)+'\n')


if __name__=='__main__':
    main()
