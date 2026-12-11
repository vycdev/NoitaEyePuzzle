"""Cross-check saved tables, checked geometry for the exact compression, input pins."""
import csv
from collections import Counter
import hashlib
import json
from time import perf_counter

import screen as sc
import clashes
import exact


def orbit(cmp,ls,rs,left,right):
    # Every transposition of symmetric right rows induces a transposition
    # of corresponding left rows that preserves all of the scores.
    def flip(x,a,b):
        return a if x==b else b if x==a else x

    assert len(ls)==len(rs)
    for (a,b),(u,v) in zip(zip(ls,ls[1:]),zip(rs,rs[1:])):
        assert Counter((flip(x,a,b),flip(y,a,b),flip(j,u,v),flip(k,u,v),t)
                       for x,y,j,k,t in cmp)==Counter(cmp)
        assert a in left[0] and b in left[0] and u in right[0] and v in right[0]


def check_geometry(v,layout):
    panels = [[v[i,k] for k in range(sum(p==i for p,q in v))] for i in range(9)]
    models,observed,cmp = clashes.analyze(panels,layout)
    for p,(_,nodes,rel,q) in models.items():
        for rows,cols in exact.BLOCKS[p]:
            assert all(nodes[r][0]<nodes[c][0] and nodes[r][1]<nodes[c][1] for r in rows for c in cols)
            assert all(nodes[c][0]==nodes[d][0] or c<d and nodes[c][0]<nodes[d][0]
                       for c in cols for d in cols if c<d)
    for (a,b,items),left,right in zip(cmp,(exact.A6,exact.B6,exact.C7),(exact.A7,exact.BC8,exact.BC8)):
        for x,y,j,k,flag in items:
            for p,r,c,block in [(a,x,y,left),(b,j,k,right)]:
                nodes = models[p][1]
                variable = nodes[r][1]<nodes[c][0] or nodes[c][1]<nodes[r][0]
                if variable:
                    assert r in block[0] and c in block[1]
    orbit(cmp[0][2],[i for i in exact.A6[0] if i!=12],[i for i in exact.A7[0] if i!=32],exact.A6,exact.A7)
    orbit(cmp[1][2],[7,4,5,0,1,3,6],list(range(19,26)),exact.B6,exact.BC8)
    assert all(min(u,v)>25 for _,_,u,v,_ in cmp[2][2])
    return [sum(t[-1] for t in items) for _,_,items in cmp]


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    out = {'potential_early':check_geometry(v,layouts['original'])}
    read = lambda k: json.loads((sc.OUT/(k+'.json')).read_text())
    screen = read('screen')
    with (sc.OUT/'edges.csv').open() as f:
        edges = list(csv.DictReader(f))
    for tag in layouts:
        records = [r for r in edges if r['view']==tag]
        for view in ['dedup','occurrence']:
            rows = [r for r in records if view=='occurrence' or int(r['first_owner'])]
            data = screen[tag][view]
            for w in range(1,19):
                mask = [r for r in rows if int(r['window'])==w]
                for last in range(2):
                    subset = [int(r['mismatch']) for r in mask if int(r['late'])==last]
                    assert [sum(subset),len(subset)]==data['by_window'][w-1][last]
            for null in [data['end'],data['transfer']['panel'],data['transfer']['shared']]:
                assert sum(null['histogram'].values())==999
                assert (1+sum(n for k,n in null['histogram'].items() if int(k)>=null['observed']))/1000==null['p']
    delta = {}
    for mode in ('uniform','distinct'):
        for method in ('by_total','by_vector'):
            mc = read('clashes')[mode][method]
            calc = read('exact')[mode][method]
            delta[mode+'_'+method]=mc['p']-calc['p']
    out['simulation_minus_exact']=delta
    files = [sc.OLD,sc.WIN,sc.FIX,sc.ROOT/'data/derived/trigrams.csv',sc.ROOT/'data/derived/messages.json']
    out['sha256'] = {str(f.relative_to(sc.ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    sc.save('audit.json',out,start)
    print(out)


if __name__=='__main__':
    main()
