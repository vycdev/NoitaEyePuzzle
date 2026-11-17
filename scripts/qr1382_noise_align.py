"""Single-worker exact-anchor proposals for shifted puzzle-noise rows."""
from qr1382_common import *
import numpy as np
from collections import defaultdict,Counter
W=468
def alignments(rows):
    lookup=defaultdict(list); candidates=defaultdict(Counter)
    # Sampling one row's windows each 8 pixels and every pixel on the matching
    # row retains all offsets, without a quadratic FFT portfolio.
    keys=np.lib.stride_tricks.sliding_window_view(rows,32,axis=1)
    weights=(1<<np.arange(31,-1,-1,dtype=np.uint64))
    hashes=(keys*weights).sum(2)
    for i in range(len(rows)):
        for x in range(0,W-31,8):lookup[int(hashes[i,x])].append((i,x))
    for j in range(len(rows)):
        for y,h in enumerate(hashes[j]):
            for i,x in lookup.get(int(h),()):
                if i<j and abs(x-y)<=W-120:candidates[(i,j)][x-y]+=1
    pairs=[]
    for (i,j),shifts in candidates.items():
        for shift,hits in shifts.items():
            if hits<2:continue
            lo=max(0,-shift);hi=min(W,W-shift)
            a=rows[i,lo+shift:hi+shift];b=rows[j,lo:hi]
            agree=int((a==b).sum());length=hi-lo
            if agree/length>=.93:pairs.append((i,j,shift,agree,length,hits))
    return pairs
