"""Pre-freeze controls and complete pair sweep."""
import time
from draws import *


def checks(tables,replay):
    walk = [[(66+i)%83 for i in range(n)] for n in LENGTHS]
    packet_shape(walk)
    for a,b in running.PAIRS:
        pair = a,b
        for x in range(82):
            row=[x]*1024+[41,x]*512
            z=running.mix(row,pair)
            assert z==audit.scan(row,a,b,False)
            assert running.restore(z,pair)==audit.scan(z,a,b,True)==row
            for y in range(82):
                v=running.mix([x,y],pair)
                assert v==audit.scan([x,y],a,b,False)
                assert running.restore(v,pair)==audit.scan(v,a,b,True)==[x,y]
        k = a,b,(a*b)%29
        plain = audit.invert(walk,k)
        for row,p in zip(running.ranks(walk),plain):
            assert running.restore(row,pair)==p[1:]
        assert emit(plain,k)==audit.forward(plain,k)==walk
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

    single = running.decide(rows,{'EN':({(2,0,0,0):0,(0,0,0,0):-0.01},-1),'FI':({},-2)})
    assert len(single['winners'])==64 and single['offer']['key']==[1,0,2]
    return dict(repeats=64*82,transitions=64*82**2,walk_cells=64*1027,faults=faults,
                tied_texts=tie['distinct'],duplicate_keys=len(single['winners']))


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
        assert results[0]['offer']['text']==[[results[0]['offer']['key'][2]]+p[1:] for p in c['plain']]
        rows.append(dict(key=c['key'],distances=verify_case(c,books),results=results))
        print(c['language'],c['key'],[(r['winners'][:3],r['minimum']) for r in results],flush=True)
    write(OUT/'development.json',dict(cases=rows,checks=report,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
