"""Small-receipt replay, without native libraries or generated files.

This checks the reported counts against one another, then independently
checks elimination after the first three stretches from the public wire.
Only the two real traversals check exhaustiveness of the initial filtering.
"""
from common import *
from qualify import old,geometry,math_checks
from exception import move
from collections import Counter

def consistent():
    math_checks()
    assert geometry()==read('controls')['spans']
    a,b=map(read,ROUTES)
    chunks=a['chunks']
    assert chunks==list(reversed(b['chunks'])) and len(chunks)==len(CHUNKS)
    for k,((lo,hi),z) in enumerate(zip(CHUNKS,chunks)):
        assert (lo,hi,k)==(z['left'],z['right'],z['index'])
        assert all(q[0]==hi-lo and q[16]==sum_interval(lo,hi) for q in z['counts'])
    report=read('coverage')
    cases=[]
    for cell,key in enumerate(CELLS):
        q=report['new'][cell]
        assert q==[sum(v) for v in zip(*(z['counts'][cell] for z in chunks))]
        prior=old()['eyes'][cell]
        combined=report['complete'][cell]
        assert combined[:16]==[x+y for x,y in zip(q,prior[:16])]
        assert combined[16]==N*(N-1)//2 and combined[0]==N
        assert combined[17:19]==[x+y for x,y in zip(q[17:19],prior[16:])]
        assert combined[19:]==q[19:]
        local=read('patterns'+str(cell))
        assert local['first_two']==read('literal'+str(cell))['local']
        pairs=local['first_two']
        assert len({h for h,m in pairs})==q[2] and all(L<=h<N for h,m in pairs)
        for t in range(2,16):
            p=[h for h,m in pairs if m%(1<<t)==(1<<t)-1]
            assert (len(p),sum(p))==(q[t],q[t+16])
        assert len(pairs)==sum(n for v,n in local['masks'].items() if int(v)&3==3)
        cases.extend((h,key) for h,m in pairs if m&7==7)
    assert sorted(cases)==[tuple(x[:2]) for x in read('witness')['records']]
    return sorted(cases)

def pattern(cards,p,a,q,b,n):
    def canonical(row):
        return [row.index(x) for x in row]
    left=cards[p][a:a+n]
    right=cards[q][b:b+n]
    assert len(left)==len(right)==n
    return canonical(left)==canonical(right)

def validate():
    t0=time.monotonic()
    wire=f.inputs()
    cases=consistent()
    cores=read('core_size')['results']
    seen=Counter()
    for h,key in cases:
        cell=CELLS.index(key)
        for stop,start,d in aliases(cell,h):
            z=move(wire,f.DECKS[stop],h,cell%2,start)
            raw=[w[:start]+body for w,body in zip(wire,z)]
            seen['replays']+=1
            if all(pattern(raw,*s) for s in SEQ[:3]):
                seen['pass_three']+=1
            for data in cores:
                assert not all(pattern(raw,*s) for s in data['check'])
    assert seen['pass_three']==read('ties')['physical']['count']
    assert seen['replays']==sum(len(row[3]) for row in read('ties')['audit'])
    assert len(cases)==sum(q[3] for q in read('coverage')['complete'])
    assert len(read('controls')['practice'])==48 and not read('physical')['survivors']
    assert len(read('controls')['nulls'])==16
    assert not any(q[15] for t in read('controls')['nulls'] for q in t['counts'])
    assert not any(t['possible'] for t in read('robust')['records']+read('damage')['records'])
    assert all(r['minimum']==sum(t[-1] for t in r['check'])-72 for r in cores)
    print('Compact checks passed',len(cases),seen,time.monotonic()-t0)
if __name__=='__main__':
    validate()
