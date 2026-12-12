"""Pre-freeze controls and complete step sweep."""
import time
from draws import *


def checks(tables,replay):
    walk = [[(66+i)%83 for i in range(n)] for n in LENGTHS]
    packet_shape(walk)
    for s in running.ORDERS:
        k = s,(s-1)%29
        plain = audit.invert(walk,k)
        for b,row,p in zip(walk,running.ranks(walk),plain):
            ring = audit.linked(len(row),s)
            next(ring)
            tags = [ring.send(x) for x in b[:-1]]
            assert sorted(tags)==list(range(len(row)))
            assert tags==list(running.route(b,s))
            assert running.restore(row,b,s)==p[1:]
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
    flat = emit([[0]+[31+i]*(n-1) for i,n in enumerate(LENGTHS)],(1,0))
    tie = running.decide(running.ranks(flat),flat,tables)
    assert len(tie['winners'])==928 and tie['distinct']==29 and tie['offer'] is None
    assert not samples.full(flat)
    # A full-support tie: keep only nonletter unclocked values, vary with time.
    r = rng_for('W554','ties')
    wide = emit([[0]+[r.randrange(29,82) for _ in range(n-1)] for n in LENGTHS],(1,0))
    all_tied = running.solve(wide,tables)
    assert all_tied['distinct']==928 and all_tied['offer'] is None
    audit.verify(wide,all_tied,replay)
    return dict(steps=32,tags=32*1018,faults=faults,tie=tie['distinct'])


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
        for s in running.ORDERS:
            h = c['key'][1]
            wire = emit(c['plain'],(s,h))
            if not samples.full(wire):
                continue
            assert wire==audit.forward(c['plain'],(s,h))
            out = running.solve(wire,tables)
            audit.verify(wire,out,replay)
            variants = [audit.invert(wire,(r,h)) for r in running.ORDERS]
            assert variants[s-1]==c['plain']
            fixed = [max(audit.score(v,t) for t in replay.values()) for v in variants]
            head = [max(audit.score([[a]+b[1:] for b in c['plain']],t)
                        for t in replay.values()) for a in range(29)]
            o = out['offer']
            sweep.append(dict(case=i,s=s,h=h,winners=out['winners'],
                errors=hamming(c['plain'],o['text']) if o else None,
                distinct=len({tuple(map(bytes,v)) for v in variants}),
                margin=out['best']-out['runner_order'],
                fixed_margin=fixed[s-1]-max(fixed[:s-1]+fixed[s:]),
                oracle=[a for a,z in enumerate(head) if z==max(head)]))
    write(OUT/'sweep.json',dict(rows=sweep,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
