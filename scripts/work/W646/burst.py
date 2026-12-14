"""Periodic two-letter error bursts, all-English alphabet, no language claim."""
import time
from itertools import product
from draws import *

def blocks(a,b):
    # Phase j chooses the tap at j+1. Keep common taps away from
    # disturbances except the intended jump from phase 12.
    allowed={j:[v for v in range(26) if (j-(v+a)%13)%13>=2] for j in range(2,12)}
    allowed[12]=[11-a]
    for s in sorted(range(-25,26),key=abs):
        r=((-b*s+41)%82)-41
        if not s or abs(r)>25:continue
        for x,y in product(range(26),repeat=2):
            if not (0<=x+r<26 and 0<=y+s<26):continue
            u,v,p,q=[(j-(k+a)%13)%13 for j,k in [(0,x),(0,x+r),(1,y),(1,y+s)]]
            if min(u,v,p,q)<2 or u==v:continue
            block=[x,y]+[allowed[j][0] for j in range(2,13)]
            for f,g in product(allowed[u],allowed[v]):
                if (b*(f-g)-s)%82:continue
                block[u],block[v]=f,g
                common=next((k for k in allowed[p] if k in allowed[q]
                             and all(j not in (u,v) or k==block[j] for j in (p,q))),None)
                if common is None:continue
                block[p]=block[q]=common
                yield block,[x+r,y+s]+block[2:]

def physical(a,b):
    key=[a,b,0]
    for block,alt in blocks(a,b):
        # Independent equality on cyclic words.
        def cycle(seq):
            return [(seq[j]+a+b*seq[(j-1-(seq[j-1]+a)%13)%13])%82 for j in range(13)]
        assert cycle(block)==cycle(alt)
        for start in range(13,40):
            lead=([0]* (start-13))+block
            plain=[0]+lead+block*101
            other=[0]+lead+alt*101
            wires=emit([plain,other],key)
            if hamming(wires[:1],wires[1:])!=1:continue
            assert wires==audit.forward([plain,other],key)
            assert audit.invert(wires,key)==[plain,other]
            ranks=running.ranks(wires)
            assert hamming(ranks[:1],ranks[1:])==1
            assert running.restore(ranks[1],(a,b))==other[1:]
            assert wires[0][start+1]!=wires[1][start+1]
            for k in range(256):
                rng=rng_for('W646','burst',a,b,k)
                fillers=[[0]+[rng.randrange(26) for _ in range(m-1)] for m in LENGTHS]
                pair=[]
                for body in (plain,other):
                    fillers[4]=body[:136]
                    w=emit(fillers,key)
                    if not samples.full(w):break
                    packet_shape(w)
                    assert audit.invert(w,key)==fillers
                    assert audit.forward(fillers,key)==w
                    pair.append(w)
                if len(pair)==2:
                    assert hamming(*pair)==1
                    return dict(clean=block,dirty=alt,t=start+1,k=k,
                                ranks=[w[start+1] for w in wires])
    return None

if __name__=='__main__':
    start=time.process_time()
    rows=[dict(a=a,b=b,witness=physical(a,b)) for a,b in running.PAIRS]
    print([(r['a'],r['b']) for r in rows if not r['witness']])
    print(rows[0])
    write(OUT/'burst.json',dict(cpu=time.process_time()-start,rows=rows))
