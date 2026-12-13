"""Pre-freeze controls and complete pair sweep."""
import time
from draws import *


def checks(tables,replay):
    walk = [[(66+i)%83 for i in range(n)] for n in LENGTHS]
    packet_shape(walk)
    from collections import Counter
    groups = {n:Counter() for n in (26,29,82)}
    for a,b in running.PAIRS:
        pair = a,b
        grid = []
        for x in range(82):
            row=[x]*135
            z=running.mix(row,pair)
            assert z==audit.scan(row,a,b,False)
            assert running.restore(z,pair)==audit.scan(z,a,b,True)==row
            assert z[41:]==z[:-41]
            grid.append(bytes(z[:41]))
        for col in zip(*grid):
            assert sorted(col)==list(range(82))
        for n in groups:
            groups[n][tuple(grid[:n])] += 1
        k = a,b,(a*b)%29
        plain = audit.invert(walk,k)
        for row,p in zip(running.ranks(walk),plain):
            assert running.restore(row,pair)==p[1:]
        assert emit(plain,k)==audit.forward(plain,k)==walk
    classes={str(n):dict(Counter(group.values())) for n,group in groups.items()}


    faults = []
    for name in ['head','length','double','range','support']:
        bad = [b[:] for b in walk]
        if name=='head': bad[0][0]=2
        if name=='length': bad[-1].pop()
        if name=='double': bad[1][1]=66
        if name=='range': bad[2][-1]=83
        if name=='support': bad=[[5 if x==0 else x for x in b] for b in walk]
        try:
            packet_shape(bad)
        except ValueError:
            faults.append(name)
        else:
            raise AssertionError(name)
    rows = [[0]*(n-1) for n in LENGTHS]
    tie = running.decide(rows,{lang:({},running.PENALTY) for lang in tables})
    assert len(tie['winners'])==1856 and tie['distinct']>1 and tie['offer'] is None
    return dict(repeats=64*82,classes=classes,walk_cells=64*1027,faults=faults,
                tied_texts=tie['distinct'])


def main():
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = checks(tables,replay)
    cases = generate(books,'development',False)
    rows = []
    for c in cases:
        results = []
        for wire in [c['wire']]+[t['wire'] for t in c['twins']]:
            out = running.solve(wire,tables)
            audit.verify(wire,out,replay)
            results.append(out)
        classes=len({tuple(map(bytes,emit(c['plain'],(*p,c['key'][2])))) for p in running.PAIRS})
        rows.append(dict(classes=classes,key=c['key'],distances=verify_case(c,books),results=results))
        print(c['language'],c['key'],[(r['winners'][:3],r['minimum']) for r in results],flush=True)
    write(OUT/'development.json',dict(cases=rows,checks=report,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
