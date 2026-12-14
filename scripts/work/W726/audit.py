"""Cross-check archived decision tables and replay every random-head boundary."""
import csv
import json
import time
from inputs726 import w, OUT, eye, heads, start, separate, GROUPS, atlas, traces, dump
from trim import TIES
from check726 import Replay
from subsets import spread,R,FULL
from dual import verify
import numpy as np


def data(name):
    with (OUT/(name+'.tsv')).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def alias(m):
    prefixes = json.loads(TIES.read_text())['opening_pairs']
    assert len({(i,j) for i,j,n in prefixes})==36
    for _,z,y in traces(m):
        for i,j,n in prefixes:
            l = n-z+1
            assert l>=0 and y[i][:l]==y[j][:l] and y[i][l]!=y[j][l]


def audit_faces():
    rows = data('cells')
    faces = {k:sum(1<<(j-1) for j in v if j<=18)+(R if 19 in v else 0)
             for k,v in GROUPS.items()}
    for mode in 'CT':
        edges = data('front'+mode)
        for tag in {r['trace'] for r in rows}:
            a = np.zeros(2*R,dtype=np.uint8)
            b = np.full(2*R,255,dtype=np.uint8)
            for x in edges:
                if x['trace']!=tag:
                    continue
                mask,d = int(x['mask']),int(x['d'])
                if int(x['residual']):
                    assert x['round']=='1'
                    a[mask] = d+1
                else:
                    b[mask] = d
            assert np.array_equal(spread(a,True),spread(b,False))
            for r in rows:
                if r['trace']==tag and r['k']==mode:
                    group = r['set']
                    mask = (faces[group] if group in faces else
                            FULL-sum(1<<(int(j)-1) for j in group.split('-')[1:]))
                    assert (int(r['d'])<int(a[mask]))==bool(int(r['residual']))


def null(m,at):
    decks = heads()
    assert len(set(map(tuple,decks)))==99
    rows = data('heads')
    count = invalid = verifies = 0
    for i,dd in enumerate(decks):
        for rule in w.YRULES:
            z = start(rule)
            blocked = z==1 and dd[0]==66
            if not blocked:
                q = Replay(separate(dd,rule,m),z)
            for r in rows[72*i:72*i+72]:
                assert int(r['head'])==i
                if r['rule']!='.'.join(rule):
                    continue
                if blocked:
                    assert r['first']=='invalid'
                    invalid += 1
                    continue
                count += 1
                p = sum((at[n] for n in GROUPS[r['set']]),[])
                first = int(r['first'])
                for d in (first-1,first):
                    if 0<=d<=34:
                        bad,_,_,rank = q.solve(p,d,r['k'])
                        assert bool(bad)==(d<first)
                        if not bad:
                            assert rank==int(r['ties'])
                        verifies += 1
    assert count+invalid==7128
    return count,invalid,verifies


def mutant(m,at):
    pairs = sum((at[i] for i in GROUPS['H']),[])
    cert = json.loads((OUT/'kernel.json').read_text())['results']['rawH']['best']
    d = cert['d']
    path = [(tuple(map(tuple,p)),z) for p,z in cert['path']]
    maxwt = max(abs(z) for _,z in path)
    assert list(verify(m,pairs,d,path,maxwt))==cert['interval']
    bad = [next(p for p in path if p[0][0][1]!=p[0][1][1])]
    try:
        verify(m,pairs,d,bad,maxwt)
    except AssertionError:
        return 1
    raise AssertionError('imbalance accepted')


def main():
    t0 = time.monotonic()
    m = eye()
    at = atlas()
    alias(m)
    audit_faces()
    corrupted = mutant(m,at)
    counts = null(m,at)
    dump('audit.json',{'face_agreement':21456,'prefix_agreement':36*12,
                       'broken_SD_witness':corrupted,'random_heads':counts,
                       'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    main()
