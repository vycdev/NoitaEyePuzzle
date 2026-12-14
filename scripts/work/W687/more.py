"""Low-duty implementations of the fixed follow-ups. See low.py for pacing."""
import low
from low import s,p,ct,pace,light
import reference, width, resolution, gap
import sys
import time
from itertools import accumulate
from collections import Counter

lib=ct.CDLL(str(s.TEMP/'extra.so'))
lib.physical.restype=p.I
lib.physical.argtypes=[p.U]*5+[p.I,p.U]
lib.counting.argtypes=width.lib.rotation.argtypes
lib.counting.restype=None
lib.ranks.argtypes=[ct.POINTER(ct.c_uint16),p.I,p.I,p.P,p.P]
lib.ranks.restype=None

packet=s.packet
validated=set()


def physical(deck,advance,key,size,text):
    k=s.key_for(deck,advance,key)
    assert s.legal(k) and s.support(k)==size
    out=ct.create_string_buffer(1027)
    assert lib.physical(b''.join(map(bytes,text)),bytes(s.LENGTHS),deck,
                        bytes(k['sites']),bytes(k['row']),advance,out)
    ends=[0]+list(accumulate(s.LENGTHS))
    rows=[list(out.raw[a:b]) for a,b in zip(ends,ends[1:])]
    assert len(s.validate_sheet(s.geometry,rows))==18
    if (deck,size) not in validated:
        assert packet(deck,advance,key,size,text)==rows
        validated.add((deck,size))
    pace()
    return rows


def single(packet,decks,other=None):
    if len(decks)>1:
        return low.check(packet,decks,other)
    columns=p.traversal(packet)
    obs=bytes(x for c in columns for x in c)
    stops=(p.I*32)(*accumulate(map(len,columns)))
    assert stops[31]==179
    out=(p.I*1)()
    low.lib.batch(obs,stops,32,decks[0],1,out)
    assert list(out)==low.primary_actual(packet,decks)
    pace()
    return list(out)


def compute(cols,decks,fn):
    chunks=[]
    for j in range(0,len(decks),64):
        chunks.append(width.compute(cols,decks[j:j+64],fn))
        pace()
    return sum(chunks,width.array('H'))


def all_scores(packet,decks,alt=None,full=False):
    cols,other,lengths=width.columns(packet)
    if alt is not None:
        _,other,alt_lengths=width.columns(alt)
        assert lengths==alt_lengths
    pace()
    a=compute(cols,decks,width.lib.levels)
    W=width.W
    if full:
        assert a==compute(other,decks,lib.counting)
    assert a[:2*W]==compute(other,decks[:2],width.lib.rotation)
    assert list(a[31::W][:2])==p.actual(packet,decks[:2])
    # width.calibration checks all remaining 32-clock scores as histograms
    # against the published scorer's identical 999 random heads.
    assert all(min(a[i::W])==max(a[i::W])==n for i,n in enumerate(lengths) if n<=27)
    pace()
    return a,lengths


def assess(a,detail=False):
    W=width.W
    n=len(a)//W
    best,raw=(p.I*n)(),(p.I*W)()
    buf=(ct.c_uint16*len(a)).from_buffer(a)
    lib.ranks(buf,n,W,best,raw)
    pace()
    # Full independent sort-based replay for both Eye comparisons.
    # For calibration validate the native rank code on the first full packet.
    if detail:
        check=[n]*n
        for w in range(W):
            col=a[w::W]
            order=sorted(range(n),key=col.__getitem__,reverse=True)
            rank=n
            for j in range(n-1,-1,-1):
                if j==n-1 or col[order[j]]!=col[order[j+1]]:
                    rank=j+1
                ix=order[j]
                check[ix]=min(check[ix],rank)
                if ix==0:
                    assert rank==raw[w]
            pace()
        assert check==list(best)
    elif not getattr(assess,'validated',False):
        assert (list(best),list(raw))==width.sort_ranks(a)
        assess.validated=True
    w=list(raw).index(min(raw))
    assert raw[w]==best[0]
    row=dict(numerator=sum(x<=best[0] for x in best),denominator=n,width=w+1,
             score=a[w],raw_min=best[0])
    if detail:
        row.update(observed=list(a[:W]),ranks=list(raw),minimum_hist=dict(Counter(best)))
    return row


if __name__=='__main__':
    assert __debug__
    p.actual=low.batches
    p.independent=low.rotated
    p.checked=single
    s.head=light(s.head)
    s.draw=light(s.draw)
    s.packet=physical
    s.make_key=light(s.make_key)
    gap.pace=pace
    width.all_scores=all_scores
    width.assess=assess
    tasks=dict(gap=gap.run,reference=reference.reference,evaluate=reference.evaluate,
               resolution=resolution.run,width=width.calibration,extend=width.eye)
    for name in sys.argv[1:]:
        tasks[name]()
        pace()
