"""Independent executable parts of the step899 prose contract; no legacy imports.

Undefined inherited source/card contracts deliberately raise SpecificationMissing.
Run with the task-local Python interpreter and -B. Single threaded.
"""
from __future__ import annotations
import hashlib
import math
import random
from dataclasses import dataclass

BINS = ((1,4),(5,8),(9,16),(17,32),(33,64))
FRONTIERS = ((0,1,2),(4,6,7,8))

class SpecificationMissing(ValueError):
    pass


def seeded(tag: str) -> random.Random:
    if not tag.startswith('899|'):
        raise ValueError('step899 namespace required')
    return random.Random(int.from_bytes(hashlib.sha256(tag.encode()).digest(),'big'))


def lag_bin(lag: int) -> int:
    for i,(lo,hi) in enumerate(BINS):
        if lo <= lag <= hi:
            return i
    raise ValueError('lag outside 1..64')


def header_mask(free, opening: int, width: int, header: int):
    return [bool(ok and opening < pos <= opening+header and
                 pos % width != width-1) for pos,ok in enumerate(free)]


def drift_masks(free_masks, openings, width: int, retention: float, tag: str):
    r=seeded(tag)
    masks=[[False]*len(f) for f in free_masks]
    decisions={}
    for group in FRONTIERS:
        records=sorted({pos//width*width for body in group
                        for pos,ok in enumerate(free_masks[body]) if ok})
        for start in records:
            k=max(0, math.floor((start-min(openings[b] for b in group)-1)/width))
            decisions[(group,start)]=r.random()<retention**k
        for body in group:
            masks[body]=[bool(ok and pos%width != width-1 and
                             decisions[(group,pos//width*width)])
                         for pos,ok in enumerate(free_masks[body])]
    return masks, decisions


def apply_common(private, common, masks):
    if len(private)!=len(common) or len(private)!=len(masks):
        raise ValueError('body count')
    out=[]
    for p,c,m in zip(private,common,masks):
        if not len(p)==len(c)==len(m): raise ValueError('body length')
        out.append([y if take else x for x,y,take in zip(p,c,m)])
    return out


def maximal_shifted_windows(a,b,min_length):
    """All maximal literal runs, including overlaps, at every oriented shift."""
    if min_length is None:
        raise SpecificationMissing('minimum length for source map')
    found=[]
    for shift in range(1-len(a),len(b)):
        i=max(0,-shift)
        stop=min(len(a),len(b)-shift)
        while i<stop:
            if a[i]!=b[i+shift]:
                i+=1
                continue
            start=i
            while i<stop and a[i]==b[i+shift]: i+=1
            if i-start>=min_length: found.append((start,start+shift,i-start))
    return sorted(found)


def map_protection(pt, openings, appendix_masks, min_length):
    protected=[[pos<=openings[b] or appendix_masks[b][pos]
                for pos in range(len(p))] for b,p in enumerate(pt)]
    windows={}
    for a in range(len(pt)):
        for b in range(a+1,len(pt)):
            spans=maximal_shifted_windows(pt[a],pt[b],min_length)
            windows[(a,b)]=spans
            for i,j,n in spans:
                for body,start in ((a,i),(b,j)):
                    for pos in range(max(0,start-1),min(len(pt[body]),start+n+1)):
                        protected[body][pos]=True
    return protected,windows


def map_keeping_null(pt, common_masks, protected, sample, tag):
    """sample(body, position, rng) draws from that body's public book.

    Caller must certify all source-map and rejection-grammar invariants using a
    complete contract. This function cannot itself claim a legal C1 null.
    """
    r=seeded(tag)
    out=[list(p) for p in pt]
    changed=0
    mutable=0
    for b,p in enumerate(pt):
        for pos,v in enumerate(p):
            if common_masks[b][pos] and not protected[b][pos]:
                mutable+=1
                out[b][pos]=sample(b,pos,r)
                changed+=out[b][pos]!=v
    if not mutable or not changed:
        raise ValueError('null failed actual shared-free-character alteration')
    return out, {'mutable':mutable,'changed':changed,'provenance':'independent'}


def backward_depths(a,b):
    depths=[]
    d=0
    for x,y in zip(a,b):
        d=d+1 if x==y else 0
        depths.append(d)
    return depths


def deep_bins(pt,pair_forks):
    """pair_forks contains authoritative (bodyA,bodyB,fork) slot origins."""
    if pair_forks is None:
        raise SpecificationMissing('pair/fork convention')
    bins=[0]*5
    for a,b,fork in pair_forks:
        depths=backward_depths(pt[a],pt[b])
        for lag in range(1,65):
            pos=fork+lag
            if pos<len(depths) and depths[pos]>=4: bins[lag_bin(lag)]+=1
    return bins


def late5(s2,bins):
    if s2 is None or bins is None:
        raise SpecificationMissing('S2/raw-bin event definition')
    tests=[(s2>=45,'S2<45'),(s2<=95,'S2>95'),(bins[0]<=6,'bin0>6'),
           (bins[1]>=8,'bin1<8'),(bins[2]<=24,'bin2>24'),
           (bins[3]>=28,'bin3<28'),(bins[4]<=24,'bin4>24')]
    return next(((False,name) for ok,name in tests if not ok),(True,'PASS'))


def source_packet(book,tag,structural_contract=None):
    seeded(tag)
    if structural_contract is None:
        raise SpecificationMissing('C1_2_5_0, lengths, OPEN, objects and status law')
    raise SpecificationMissing('authoritative independent structural implementation')


def observe(pt,ciphertext,card_contract=None):
    if card_contract is None:
        raise SpecificationMissing('MAPW/S2/CMm5/JOINT51 complete card predicates')
    raise SpecificationMissing('authoritative independent card implementation')


def joint(mapw,late,packet_map,packet_late):
    if packet_map!=packet_late: raise ValueError('different-packet conjunction')
    if not isinstance(mapw,bool) or not isinstance(late,bool):
        raise SpecificationMissing('same-packet MAPW/LATE5 booleans')
    return mapw and late


def floor(mapw,n,machine):
    if n<=0 or not 0<=mapw<=n: raise ValueError('denominator')
    return max(.02,.5*mapw/n*({'I_ARC':168,'K_N1':135}[machine]/512))


def final_label(cells,integrity=True,controls=True):
    if not integrity or not controls: return 'FAILED_CONTROL'
    if cells is None: return 'BUILD_BLOCKED'
    if not cells['agreement']: return 'REBUILD_DISAGREES'
    if cells['drift']: return 'UNPOWERED'
    if not cells['I_U1']: return 'RED_TEAM_FAILS'
    if not cells['I_U2']: return 'RED_TEAM_SPLIT'
    if cells['K_U1'] and cells['K_U2']: return 'BOTH_MACHINES_HOLD'
    return 'RED_TEAM_HOLDS'
