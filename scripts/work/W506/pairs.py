"""Validate all weighted phase subsets and count overlaps via CSV."""
import csv
import hashlib
import itertools
import json
import math
from collections import Counter
from screen import OUT,BULK


def main():
    hits=[set() for _ in range(83)]
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            t=int(x['index'])-2
            if t>=0:
                hits[t%83].add(int(x['digits_base5'],5))
    old=(OUT/'intersect.txt').read_text().splitlines()
    runs=[]
    previous=None
    for i in range(2 if old[-1].startswith('cap 1') else 1):
        path=BULK/f'weighted{i}.txt'
        lines=path.read_text().splitlines()
        status=lines[0].split()
        runs.append(dict(status=status,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                         bytes=path.stat().st_size))
        if status[0]=='cap':
            continue
        subsets={frozenset(map(int,t.split())) for t in lines[1:]}
        assert len(subsets)==len(lines)-1==int(status[1])
        for group in subsets:
            assert len(group)==20 and min(group)>=0 and max(group)<83
            assert len(set.union(*(hits[j] for j in group)))<=54
        if previous is not None:
            assert previous==subsets
        previous=subsets
    if previous is not None:
        size=len(previous)
        assert math.comb(size,2)<=100000000
        frequencies=Counter(itertools.chain.from_iterable(previous))
        histogram=Counter(len(x&y) for x,y in itertools.combinations(previous,2))
        incidence=[frequencies[j] for j in range(83)]
        overlap=[histogram[j] for j in range(21)]
        assert sum(incidence)==20*size
        assert sum(v*j for j,v in enumerate(overlap))==sum(math.comb(x,2) for x in incidence)
        if not old[-1].startswith('cap'):
            assert list(map(int,old[-2].split()))==incidence
            assert list(map(int,old[-1].split()))==overlap
        print(size,overlap)
    else:
        incidence=overlap=None
    (OUT/'pairs.json').write_text(json.dumps(dict(runs=runs,incidence=incidence,overlap=overlap))+'\n')


if __name__=='__main__':
    main()
