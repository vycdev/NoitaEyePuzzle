"""Common boundary schedules for marker-deleted BWT blocks."""
from functools import lru_cache
import itertools as it
import time, json
from test import OUT, inputs, frame, rng
from extend import mtf, replay_mtf, bwt, gaps
from trim import inverse

@lru_cache(maxsize=16384)
def decoded_suffix(b,i,p,replay):
    # Decoding at a reset is causal. Stopping at j therefore gives
    # exactly the first j-i entries, even if the full suffix is longer.
    decode=replay_mtf if replay else mtf
    return bytes(2*v for v in decode(b[i:],p))

def schedules(packet,p,k,replay=False):
    end=max(map(len,packet))
    def legal(i,j):
        # A failed block in any one panel forbids the edge.
        for b in packet[::-1 if replay else 1]:
            if len(b)<=i: continue
            x=decoded_suffix(b,i,p,replay)[:j-i]
            if replay:
                if not inverse(x,2*k+1): return False
            else:
                if not gaps(x,k): return False
        return True
    if replay:
        @lru_cache(None)
        def count(i):
            if i==end: return 1
            return sum(count(j) for j in range(end,i,-1)
                       if (j==end or j-i>1) and legal(i,j))
        return count(0)
    ways=[1]+[0]*end
    edges=[]
    for i in range(end):
        if not ways[i]: continue
        for j in range(min(i+2,end),end+1):
            if legal(i,j):
                edges.append((i,j))
                ways[j]+=ways[i]
    return ways[-1],edges

def brute(packet,p,k):
    n=max(map(len,packet))
    total=0
    for mask in range(1<<(n-1)):
        boundaries=[0]+[j for j in range(1,n) if mask>>(j-1)&1]+[n]
        if any(j==i+1 and j!=n for i,j in zip(boundaries,boundaries[1:])): continue
        if all(inverse(bytes(v*2 for v in replay_mtf(b[i:j],p)),2*k+1)
               for i,j in zip(boundaries,boundaries[1:]) for b in packet if b[i:j]):
            total+=1
    return total

def controls():
    totals=[]
    for case in range(24):
        r=rng('block',case)
        k=r.randrange(84)
        p=case%3
        packet=[bytes(r.randint(1,83) for _ in range(n)) for n in (6,7,9)]
        assert brute(packet,p,k)==schedules(packet,p,k)[0]==schedules(packet,p,k,True)
        widths=[r.randint(12,40) for _ in range(12)]
        wires=[]
        for n in [98,102,117,101,136,123,118,119,113]:
            wire=b''
            for width in widths:
                if len(wire)==n: break
                x,g=bwt(bytes(2*r.randint(1,83) for _ in range(min(width,n-len(wire)))),k)
                wire+=mtf(bytes(v//2 for v in x),p,True)
            assert len(wire)==n
            wires.append(wire)
        value=schedules(wires,p,k)[0]
        assert value>0 and value==schedules(wires,p,k,True)
        totals.append(value)
    return totals

if __name__=='__main__':
    start=time.perf_counter()
    totals=controls()
    print('positive schedules',totals,flush=True)
    bodies,_,_=inputs()
    rows=[]
    for p,d,r in it.product(range(3),range(2),range(2)):
        packet=[frame(b,(d,r,0)) for b in bodies]
        modes=[]
        for k in range(84):
            count,edges=schedules(packet,p,k)
            assert count==schedules(packet,p,k,True)
            modes.append([count,edges])
        print(p,d,r,sum(t for t,e in modes),max((j for t,e in modes for i,j in e),default=0),flush=True)
        rows.append(dict(pipeline=p,drop=d,reverse=r,modes=modes))
    receipt=dict(seconds=time.perf_counter()-start,positive=totals,rows=rows)
    (OUT/'blocks.json').write_text(json.dumps(receipt))
    print(receipt['seconds'])
