"""Supply the previous-distance scan and audit its results with raw pair tests."""
from itertools import chain
import json
from pathlib import Path
import subprocess
from time import monotonic

import numpy as np
from sun import OUT, SEG, T, books, forward, load, locations, rng

BIN = Path('generated/work_W579/verse')


def scan(rows,f,K):
    lines = [f'{len(rows)} {len(f)} {len(K)}']
    for v in chain(rows,f,K):
        lines.append(' '.join(map(str,[len(v),*v])))
    out = subprocess.check_output([BIN],input='\n'.join(lines)+'\n',text=True)
    return [list(map(int,r.split())) for r in out.splitlines()]


def check(rows,arm,K,result):
    # Independent schedule from inverse location tracker. Flatten poems, mask seams.
    f = locations(SEG)[arm].argsort(axis=1).astype(np.uint8)
    x = np.frombuffer(b''.join(K),dtype=np.uint8)
    ends = np.cumsum([len(v) for v in K])
    remaining = np.repeat(ends,list(map(len,K)))-np.arange(len(x))
    for row,(m,count,t0,r,s) in zip(rows,result):
        found = longer = 0
        for t in range(len(row)-m+1):
            pairs = [(i,j) for j in range(1,m) for i in range(j)]
            pairs.sort(key=lambda ij: row[t+ij[0]]!=row[t+ij[1]])
            a,b = pairs[0]
            cand = np.flatnonzero((f[t+a,x[a:len(x)-m+1+a]]==f[t+b,x[b:len(x)-m+1+b]])
                                  == (row[t+a]==row[t+b]))
            cand = cand[remaining[cand]>=m]
            for i,j in pairs[1:]:
                cand = cand[(f[t+i,x[cand+i]]==f[t+j,x[cand+j]])==(row[t+i]==row[t+j])]
                if not len(cand):
                    break
            if len(cand):
                found += len(cand)
                if t==t0:
                    assert s+(ends[r-1] if r else 0) in cand
                if t+m<len(row):
                    q = cand[remaining[cand]>m]
                    for i in range(m):
                        q = q[(f[t+i,x[q+i]]==f[t+m,x[q+m]])==(row[t+i]==row[t+m])]
                    longer += len(q)
        assert found==count and longer==0
        v = [f[t0+i,c] for i,c in enumerate(K[r][s:s+m])]
        assert len(v)==m
        assert all((v[i]==v[j])==(row[t0+i]==row[t0+j]) for i,j in pairs)
    # Check no-double maximum via each step's single swapped pair.
    m,count,t,r,s = result[-1]
    run = np.ones(len(x),dtype=np.int16)
    best = ties = 0
    for j in range(T):
        if j:
            moved = np.flatnonzero(f[j]!=f[j-1])
            clash = x[1:]==x[:-1]
            if len(moved):
                a,b = moved
                clash ^= ((x[1:]==a)|(x[1:]==b)) & ((x[:-1]==a)|(x[:-1]==b))
            run[1:] = 1+np.where(clash|(remaining[:-1]==1),0,run[:-1])
        peak = int(run.max())
        if peak>=best:
            if peak>best:
                best,ties = peak,0
            ties += int((run==peak).sum())
    assert (best,ties)==(m,count)
    v = [f[t+i,c] for i,c in enumerate(K[r][s:s+m])]
    assert all(a!=b for a,b in zip(v,v[1:]))


def main():
    start = monotonic()
    rows = [r[1:] for r in load().values()]
    out = []
    for bi,K in enumerate(books()):
        for arm,f in enumerate(forward(SEG)):
            gen = rng('verse',2*bi+arm)
            label = gen.sample(range(83),83)
            good = [[label[f[i,c]] for i,c in enumerate(v[:T])] for v in K[:9]]
            bad = [v.copy() for v in good]
            for row in bad:
                row[1] = row[0] if row[1]!=row[0] else (row[0]+1)%83
            for i,v in enumerate(K[:9]):
                assert scan([good[i],bad[i]],f,[v[:T]])[0][0]==T
                assert scan([bad[i]],f,[v[:T]])[0][0]<T
            res = scan(rows,f,K)
            print(bi,arm,res,monotonic()-start,flush=True)
            out.append(res)
            check(rows,arm,K,res)
    (OUT/'verse.json').write_text(json.dumps(dict(seconds=monotonic()-start,
        scans=out),indent=1)+'\n')


if __name__=='__main__':
    main()
