"""Pre-freeze controls and complete pair sweep."""
import time
from draws import *


def checks(tables,replay):
    walk = [[(66+i)%83 for i in range(n)] for n in LENGTHS]
    packet_shape(walk)
    for prev in range(83):
        for r,z in enumerate(audit.CHART[prev]):
            assert z==r+(r>=prev) and z-(z>prev)==r
        for t in range(1,136):
            shift = sum([17]*t)%82
            for z in range(82):
                r = (z+17*t)%82
                assert (r-shift)%82==z and (z+shift)%82==r
                v = audit.CHART[prev][r]
                assert (v-(v>prev)-17*t)%82==z
    for a in range(1,9):
        # b is absent from both singleton functions.
        for u in range(82):
            for v in range(82):
                for x in range(82):
                    z = running.mix([x],(a,1),(u,v))
                    assert running.restore(z,(a,8),(u,v))==[x]
                    assert z==[(x+u+a*v)%82]
    for a,b in running.PAIRS:
        pair = a,b
        for carry in [(0,0),(81,41)]:
            seen = set()
            for n in range(82**2):
                block = list(divmod(n,82))
                mixed = running.mix(block,pair,carry)
                assert mixed==audit.scan(block,a,b,False,carry)
                assert running.restore(mixed,pair,carry)==audit.scan(mixed,a,b,True,carry)==block
                seen.add(tuple(mixed))
            assert len(seen)==82**2
        # The response is linear in differences. Test every nonzero pair error.
        base = [23,45,17,31,53,71,42,19,34]
        plain = running.restore(base,pair)
        for n in range(1,82**2):
            d,e = divmod(n,82)
            mod = base[:]
            mod[2:4] = [(17+d)%82,(31+e)%82]
            dec = running.restore(mod,pair)
            assert audit.scan(mod,a,b,True)==dec
            assert dec[:2]==plain[:2] and dec[2:4]!=plain[2:4] and dec[6:]==plain[6:]
            assert dec[4:6]==[(plain[4]-d)%82,(plain[5]-e)%82]
            short = running.restore(mod[:5],pair)
            assert short[4]==(running.restore(base[:5],pair)[4]-d-a*e)%82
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
    return dict(pairs=128*82**2,tails=8*82**3,errors=64*6723,deletions=83*82,clock=135*82,combined=83*82*135,walk_cells=64*1027,faults=faults,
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
