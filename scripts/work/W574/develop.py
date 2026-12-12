"""Pre-freeze controls and complete pair sweep."""
import time
from draws import *


def checks(tables,replay):
    walk = [[(66+i)%83 for i in range(n)] for n in LENGTHS]
    packet_shape(walk)
    grid = [x for i in range(82*82) for x in divmod(i,82)]
    for a,b in running.PAIRS:
        pair = a,b
        mixed = running.mix(grid,pair)
        assert mixed==audit.matrix(grid,a,b,False)
        assert running.restore(mixed,pair)==audit.matrix(mixed,a,b,True)==grid
        assert len(set(zip(mixed[::2],mixed[1::2])))==82**2
        for tail in range(82):
            sample = [tail,81-tail,tail]
            m = running.mix(sample,pair)
            assert m[-1]==tail and running.restore(m,pair)==audit.matrix(m,a,b,True)==sample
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
    # All zero suffixes are fixed by every shear. Force a score tie.
    rows = [[0]*(n-1) for n in LENGTHS]
    tie = running.decide(rows,{lang:({},running.PENALTY) for lang in tables})
    assert len(tie['winners'])==1856 and tie['distinct']==29 and tie['offer'] is None
    single = running.decide(rows,{'EN':({(2,0,0,0):0},-1),'FI':({},-2)})
    assert len(single['winners'])==64 and single['offer']['key']==[1,1,2]
    return dict(pairs=64*82**2,tails=64*82,walk_cells=64*1027,faults=faults,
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
        rows.append(dict(key=c['key'],distances=verify_case(c,books),results=results))
        print(c['language'],c['key'],[(r['winners'][:3],r['minimum']) for r in results],flush=True)
    write(OUT/'development.json',dict(cases=rows,checks=report,cpu=time.process_time()-start))
    start = time.process_time()
    sweep = []
    for i,c in enumerate(cases):
        h = c['key'][-1]
        head = [max(audit.score([[a]+b[1:] for b in c['plain']],t)
                    for t in replay.values()) for a in range(29)]
        for pair in running.PAIRS:
            key = [*pair,h]
            wire = emit(c['plain'],key)
            if not samples.full(wire):
                sweep.append(dict(case=i,key=key,missing=True))
                continue
            assert wire==audit.forward(c['plain'],key)
            out = running.solve(wire,tables)
            audit.verify(wire,out,replay)
            variants = {r:audit.invert(wire,(*r,h)) for r in running.PAIRS}
            assert variants.pop(pair)==c['plain']
            assert c['plain'] not in variants.values()
            def violations(n):
                return min(sum(x>=29 for b in v for x in b[1:n]) for v in variants.values())
            o = out['offer']
            sweep.append(dict(case=i,key=key,winners=out['winners'],
                errors=hamming(c['plain'],o['text']) if o else None,
                distinct=1+len({tuple(map(bytes,v)) for v in variants.values()}),
                minimum=violations(None),prefix=violations(25),
                margin=out['best']-out['runner_pair'],
                oracle=[a for a,z in enumerate(head) if z==max(head)]))
    write(OUT/'sweep.json',dict(rows=sweep,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
