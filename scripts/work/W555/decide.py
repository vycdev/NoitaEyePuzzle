"""Opening-only feasibility, with separate independent audit."""
from screen import read, write
from held import graph,sat,bounded


def decoy(packet):
    assert packet['crib'][0][:2]==packet['crib'][1][:2]
    wire=[r[:] for r in packet['glyphs']]
    assert wire[0][:2]==wire[1][:2]
    wire[1][1]=next(x for x in range(83) if x not in wire[1][:3])
    return packet|dict(glyphs=wire)


def backward(packet,move,witness):
    deck,sites=witness['deck'],witness['sites']
    assert sorted(deck)==sorted(move)==list(range(83))
    assert 8<=sum(i!=x for i,x in enumerate(move))<=16
    assert len(set(sites))==len(sites)==27 and sites[26]==0
    assert all(0<=s<83 and (s+1)%83 not in sites and move[s]!=82 for s in sites)
    for row,glyphs in zip(packet['crib'],packet['glyphs'],strict=True):
        for j,(token,g) in enumerate(zip(row,glyphs,strict=True)):
            pos=sites[token]
            for t in reversed(row[:j]):
                pos=((move[pos] if t==26 else pos)+1)%83
            assert deck[pos]==g


def test(packet,event):
    out={}
    for name,fn in [('graph',graph),('sat',sat)]:
        verdict,cpu,witness=bounded(fn,packet,event)
        if witness:
            backward(packet,event['move'],witness)
        out[name]=dict(verdict=verdict,cpu=cpu,witness=witness)
    a,b=[r['verdict'] for r in out.values()]
    assert a==b or 'UNKNOWN' in (a,b)
    return out


def filter_box(box):
    packet,events=read(box/'in.json')
    bad=decoy(packet)
    rows=[dict(index=m['index'],move=m['move'],opening=test(packet,m),decoy=test(bad,m)) for m in events]
    write(box/'out.json',rows)
