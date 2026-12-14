"""Replay all eight tests by order statistics, including all calibration ties and controls."""
import json
import time

import numpy as np
from common import X, TMP, OUT, READ, rng, grid, score, output
from reproduce import build, pvalue


def verify():
    t0 = time.perf_counter()
    d = np.load(TMP/'envelope.npy')
    tables = [build(v,'KR') for v in d.reshape(8,2,3,30000,2)]
    ref = json.loads((OUT/'envelope.json').read_text())
    target = json.loads((OUT/'target.json').read_text())
    def replay(a):
        numbers = np.stack([pvalue(a,t) for t in tables],axis=-1)
        p = numbers.max(-2)
        # Reject the smallest remaining p until the threshold fails.
        q = p.copy()
        flag = np.zeros_like(p,dtype=bool)
        for _ in range(8):
            k = (q<999999).sum(axis=-1,keepdims=True)
            smallest = q.min(axis=-1,keepdims=True)
            take = (k>0) & (q==smallest) & (20*k*smallest<=20001)
            flag |= take
            q = np.where(take,999999,q)
            # If no member of a packet can be rejected, stop testing that packet.
            q = np.where(take.any(-1,keepdims=True),q,999999)
        return numbers,flag
    rows = np.array([target['eyes'][k]['counts'] for k in READ])[None]
    numbers,flags = replay(rows)
    assert np.array_equal(numbers[0],np.array(ref['eye']['local'])[:,0])
    assert flags[0].tolist()==ref['eye']['flags']
    raw = numbers[0].max(0)
    # Closed Bonferroni, including all 255 nonempty subsets.
    adj = np.zeros(8,int)
    for mask in range(1,256):
        member = np.flatnonzero(mask & (1<<np.arange(8)))
        adj[member] = np.maximum(adj[member],min(20001,len(member)*raw[member].min()))
    assert adj.tolist()==ref['eye']['holm']
    g = rng('envelope','n3')
    n3 = score(grid([X.n3_packet(g) for _ in range(500)]))
    for name,v in [('n3',n3),('matched',np.load(TMP/'exact.npy'))]:
        assert replay(v)[1].sum(0).tolist()==ref[name]['flags']
    own = np.load(TMP/'own.npz')['counts']
    for h in range(4):
        for l in range(2):
            verified = replay(own[h,l])[1].sum(1)
            for k in (h,h+4):
                assert verified[:,k].tolist()==ref['false'][k][l]
    output('verify_envelope',dict(replayed=500+9999+52000,holm=adj.tolist(),seconds=time.perf_counter()-t0))
    print(adj)


if __name__ == '__main__':
    verify()
