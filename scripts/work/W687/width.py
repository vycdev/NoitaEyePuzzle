"""Prefix length sensitivity, including the full width search in every null."""
from array import array
from bisect import bisect_left
from collections import Counter
import ctypes as ct
from itertools import accumulate
from random import Random
import sys
import time

import primary as p
import source as s

W = max(s.LENGTHS)
lib = ct.CDLL(str(s.TEMP/'width.so'))
for f in (lib.levels,lib.rotation):
    f.argtypes = [p.U,p.P,p.I,p.U,p.I,ct.POINTER(ct.c_uint16)]
    f.restype = None


def columns(packet):
    # Handle truncated bodies explicitly. Original observations() assumes
    # every path reaches 32. Here only prefix lengths reached are eligible.
    seen = {r[1:t+1] for r in packet for t in range(1,len(r))}
    cols = [[] for _ in range(W)]
    for prefix in sorted(seen,key=lambda x:(len(x),x[-1])):
        cols[len(prefix)-1].append(prefix[-1])
    replay = p.traversal(packet,W)
    assert cols == [sorted(c) for c in replay]
    lengths = list(accumulate(map(len,cols)))
    assert lengths[31] == 179 and lengths[-1] == 918
    assert lengths == [sum(max(0,min(t,len(r)-1)-max(
        (s.lcp(r[1:],a[1:]) for a in packet[:i]),default=0))
        for i,r in enumerate(packet)) for t in range(1,W+1)]
    return cols,replay,lengths


def compute(cols,decks,fn):
    obs = bytes(c for col in cols for c in col)
    stops = (p.I*W)(*accumulate(map(len,cols)))
    data = array('H',[0])*(W*len(decks))
    buf = (ct.c_uint16*len(data)).from_buffer(data)
    fn(obs,stops,W,b''.join(decks),len(decks),buf)
    return data


def all_scores(packet,decks,alt=None,full=False):
    cols,other,lengths = columns(packet)
    if alt is not None:
        _,other,alt_lengths = columns(alt)
        assert lengths==alt_lengths
    a = compute(cols,decks,lib.levels)
    # All real/null rows for the Eye comparison. For synthetic cases
    # audit the fixed deck and first null at every width, every row at 32.
    count = len(decks) if full else 2
    b = compute(other,decks[:count],lib.rotation)
    assert a[:len(b)]==b
    assert list(a[31::W])==p.actual(packet,decks)
    assert all(min(a[i::W])==max(a[i::W])==n for i,n in enumerate(lengths) if n<=27)
    return a,lengths


def count_ranks(a):
    rows = len(a)//W
    best,raw = [rows]*rows,[]
    for w in range(W):
        col = a[w::W]
        freq = Counter(col)
        rank,running = {},0
        for v in sorted(freq,reverse=True):
            running += freq[v]
            rank[v]=running
        raw.append(rank[col[0]])
        best = [min(x,rank[v]) for x,v in zip(best,col)]
    return best,raw


def sort_ranks(a):
    n = len(a)//W
    best,raw = [n]*n,[]
    for w in range(W):
        col = a[w::W]
        order = sorted(col)
        upper = [n-bisect_left(order,v) for v in col]
        raw.append(upper[0])
        for r,v in enumerate(upper):
            if v<best[r]:
                best[r]=v
    return best,raw


def assess(a,detail=False):
    best,raw = count_ranks(a)
    assert (best,raw)==sort_ranks(a)
    w = raw.index(best[0])
    numerator = sum(x<=best[0] for x in best)
    assert numerator==len(best)-bisect_left(sorted(-x for x in best),-best[0])
    row = dict(numerator=numerator,denominator=len(best),
               width=w+1,score=a[w],raw_min=best[0])
    if detail:
        row.update(observed=list(a[:W]),ranks=raw,minimum_hist=dict(Counter(best)))
    return row


def calibration():
    t0 = time.perf_counter()
    p.require_calibration()
    original = s.read(s.OUT/'calibration.json')
    records = []
    for case,value in zip(original['cases'],s.seeds()):
        i,lang,size=case['i'],case['lang'],case['size']
        rng,a,b,row = s.pair(i,value,lang,size)
        assert all(row[k]==case[k] for k in row)
        decks = [p.D]+[s.head(rng,p.D) for _ in range(999)]
        for field,rows in [('plant',a),('control',b)]:
            data,lengths=all_scores(p.frame(rows),decks)
            check32=p.summarize(data[31],list(data[31+W::W]))
            check32['histogram']={str(k):v for k,v in check32['histogram'].items()}
            assert case[field]==check32
            row[field]=assess(data)
        records.append(dict(i=i,lang=lang,size=size,plant=row['plant'],control=row['control']))
        if (i+1)%16==0:
            print('width pairs',i+1,time.perf_counter()-t0,flush=True)
    stats=p.grade(records)
    p.write('width_calibration',dict(cells=stats,records=records,counts=lengths,
            seconds=time.perf_counter()-t0))
    print(stats)


def holm(nums):
    out = {}
    running = 0
    for i,k in enumerate(sorted(nums,key=nums.get)):
        running=max(running,nums[k]*(len(nums)-i))
        out[k]=min(10000,running)
    return out


def eye():
    t0=time.perf_counter()
    cert=s.read(s.OUT/'width_calibration.json')
    assert p.grade(cert['records'])==cert['cells']
    assert all(r['passed'] for r in cert['cells'].values())
    packet,other=p.eye_packet()
    master=Random(687)
    for _ in range(134):
        value=master.getrandbits(128)
    rng=Random(value)
    decks=[p.D,p.SHORT]+[s.head(rng,p.D) for _ in range(9999)]
    assert all(d[74:]==p.TAIL and sorted(d)==s.IDENTITY for d in decks)
    data,lengths=all_scores(packet,decks,other,True)
    assert lengths==cert['counts']
    null=data[2*W:]
    results={}
    for i,k in enumerate(('D','D9')):
        test=assess(data[i*W:(i+1)*W]+null,True)
        test['other_score']=data[(1-i)*W+test['width']-1]
        results[k]=test
    nums={k:r['numerator'] for k,r in results.items()}
    orig=s.read(s.OUT/'eye.json')['stats']
    assert all(r['observed'][31]==orig[k]['score'] for k,r in results.items())
    combined=holm({**nums,**{k+'32':r['numerator'] for k,r in orig.items()}})
    p.write('width_eye',dict(counts=lengths,stats=results,holm_over_10000=holm(nums),
                             combined=combined,seconds=time.perf_counter()-t0))
    print(nums,holm(nums),combined)


if __name__=='__main__':
    assert __debug__
    {'calibrate':calibration,'eyes':eye}[sys.argv[1]]()
