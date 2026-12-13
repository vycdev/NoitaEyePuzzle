"""E3: exact run parity and unordered or involution-reversed pairs."""
import itertools
import json
import math
import time
from circle import code, eyes, out, partitions
from flags import flag
from reverse import endpoints, paths, involutions, encode


def allowed_pairs(row):
    if sum(a==row[i-1] for i,a in enumerate(row))>1:
        return None
    pred = {a:{row[i-1] for i,b in enumerate(row) if b==a} for a in set(row)}
    return {tuple(sorted((b,a))) for a,values in pred.items() if len(values)==1
            for b in values if a!=b}


def alternate(row):
    start = [i for i in range(len(row)) if row[i]==row[(i+1)%len(row)]]
    if len(start)>1:
        return None
    return {(a,b) for a,b in itertools.combinations(sorted(set(row)),2)
            if any(all(v!=x or row[i-1]==y for i,v in enumerate(row))
                   for x,y in ((a,b),(b,a)))}


def check(t,d,stride,signed):
    row = tuple(t[i*stride%len(t)] for i in range(len(t)))
    edges = allowed_pairs(row)
    other = alternate(row)
    assert edges==other
    if edges is None:
        return 'double'
    first = endpoints(t,signed,edges)(d)
    second = paths(t,d,signed,other)
    assert first==second
    return 'possible' if first else 'collision'


def tiny():
    counts = dict(pos=0,neg=0)
    for n in range(2,6):
        words = list(partitions(n))
        for signed in (False,True):
            for d in range(1,n):
                if math.gcd(n,d)!=1:
                    continue
                for stride in sorted({1,d}):
                    seq = [i*stride%n for i in range(n)]
                    good = set()
                    for x in words:
                        for mate in involutions(set(x),{}) if signed else [list(range(n))]:
                            p = encode(x,d,mate)
                            for i in range(n):
                                order = seq[i:]+seq[:i]
                                symbols = dict(zip(order,flag((p[k] for k in order),2)))
                                good.add(code(symbols[j] for j in range(n)))
                    for t in words:
                        assert (check(t,d,stride,signed)=='possible')==(t in good)
                        counts['pos' if t in good else 'neg'] += 1
    return counts


if __name__=='__main__':
    start = time.perf_counter()
    report = dict(tiny=tiny())
    print(report,flush=True)
    t = eyes()[4]
    n = len(t)
    for signed in (False,True):
        for mode in ('physical','traversal'):
            records = report[f'{signed}_{mode}'] = {}
            for d in range(1,n):
                if math.gcd(d,n)!=1:
                    continue
                if mode=='physical' and d*2>n:
                    records[d] = records[n-d]
                    continue
                if time.perf_counter()-start>1200:
                    records[d] = 'unknown'
                    continue
                try:
                    records[d] = check(t,d,1 if mode=='physical' else d,signed)
                except TimeoutError:
                    records[d] = 'unknown'
                if len(records)%10==0:
                    print(signed,mode,len(records),time.perf_counter()-start,flush=True)
            print(signed,mode,[k for k,v in records.items() if v in ('possible','unknown')],time.perf_counter()-start,flush=True)
            (out/'combined.json').write_text(json.dumps(report)+'\n')
