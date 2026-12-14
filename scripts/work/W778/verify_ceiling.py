"""Reconstruct the inequality rows and replay integer dual bounds, without an LP solver."""
import gzip
import json
import time
from collections import Counter

import numpy as np
from common import OUT,TMP,X,READ,rng,grid,score,output


def verify(packets,eye,draws,proof,summary):
    # Rebuild the Pareto front of required counts by literal pairwise comparisons.
    starts = [int(not r.endswith(('F3U0','F3U1','c1'))) for r in READ]
    def front(row):
        out = []
        for f in [0,1]:
            z = {tuple(v) for v,s in zip(row,starts) if s==f}
            for k,r in sorted(z,key=lambda t:(t[1],t[0]),reverse=True):
                if not any((a,b)!=(k,r) and a>=k and b>=r for a,b in z):
                    out.append((f,k,r))
        return tuple(out)
    fixed = front(eye)
    # A rectangle's bits mark the indices of its calibration packets.
    memo = {}
    def events(l,f,k,r):
        key = (l,f,k,r)
        if key not in memo:
            v = draws[l,f]
            e = (v[:,0]<=k)&(v[:,1]<=r)
            memo[key] = int.from_bytes(np.packbits(e).tobytes(),'little')
        return memo[key]
    def possible(x):
        for l in range(2):
            used = [0,0]
            for f,k,r in fixed+x:
                used[f] |= events(l,f,k,r)
            if max(map(int.bit_count,used))>249:
                return False
        return True
    pts = Counter(front(row) for row in packets.tolist())
    kept = {p:v for p,v in pts.items() if possible(p)}
    nk,nr = np.vstack([packets.reshape(-1,2),np.array(eye)]).max(0).tolist()
    def idx(f,k,r):
        return (f*(nk+1)+k)*(nr+1)+r
    first = idx(2,0,0)
    # Each row has a right-hand side and one or more pairs (variable id, coefficient).
    rows = []
    for f in range(2):
        for l in range(2):
            terms = Counter(idx(f,k,r) for k,r in draws[l,f].tolist() if k<=nk and r<=nr)
            rows.append((249,tuple(terms.items())))
        for k in range(nk+1):
            for r in range(nr+1):
                u = idx(f,k,r)
                if k:
                    rows.append((0,((u,1),(u-nr-1,-1))))
                if r:
                    rows.append((0,((u,1),(u-1,-1))))
    for item in fixed:
        rows.append((-1,((idx(*item),-1),)))
    for i,pattern in enumerate(kept,first):
        rows.extend((0,((i,1),(idx(*cell),-1))) for cell in pattern)
    objective = [0]*first+list(kept.values())
    def replay(node_id,path,parent):
        a = proof[node_id]
        assert a['path']==path and node_id==a['id']
        constraints = rows+[(0,((j,1),)) if v==0 else (-1,((j,-1),)) for j,v in path]
        scale = a['cert']['scale']
        assert scale>0
        residual = [scale*w for w in objective]
        cost = 0
        for i,mult in a['dual']:
            assert 0<=i<len(constraints) and isinstance(mult,int) and mult>0
            b,q = constraints[i]
            cost += mult*b
            for j,r in q:
                residual[j] -= r*mult
        cap = min(parent,(cost+sum(max(0,t) for t in residual))//scale)
        assert cap==a['cap']
        if 'children' not in a:
            return cap
        assert 0<=a['split']<first and len(a['children'])==2
        return max(replay(sub,path+[[a['split'],v]],cap) for v,sub in enumerate(a['children']))
    answer = replay(0,[],sum(objective))
    assert answer==summary['bound']
    return dict(bound=answer,packets_remaining=sum(objective),variables=len(objective),constraints=len(rows))


if __name__ == '__main__':
    t0 = time.perf_counter()
    cal = np.load(TMP/'envelope.npy',mmap_mode='r')[0,1,:,:2,10000:,:]
    ref = json.loads((OUT/'target.json').read_text())
    eye = [ref['eyes'][n]['counts'] for n in READ]
    g = rng('envelope','n3')
    packets = {'N3':score(grid([X.n3_packet(g) for _ in range(500)])),
               'N1':np.load(TMP/'exact.npy')}
    res = {}
    info = json.loads((OUT/'branches.json').read_text())
    for name,p in packets.items():
        proof = json.loads(gzip.decompress((TMP/f'proof_{name}.json.gz').read_bytes()))
        res[name] = verify(p,eye,cal,proof,info[name])
        output('dual_'+name,proof)
    print(res)
    output('verify_ceiling',dict(results=res,seconds=time.perf_counter()-t0))
