"""Independent audits for the follow-ups. No new hypotheses or selection."""
import itertools
import json
import time
from collections import Counter

import numpy as np
from common import OUT, TMP, L, READ, DK, output
from geometry import canonical
from envelope import build
from reproduce import FRAMES


def get(k):
    return json.loads((OUT/(k+'.json')).read_text())


def every_order():
    # W721 U0 wire labels. Compare all two-step residues, no feasibility filters.
    groups, base = canonical()
    unique = sorted({t for c,a,b in groups for t in (a,b)})
    code = {u:i for i,u in enumerate(unique)}
    ix,iy = np.array([(code[a],code[b]) for c,a,b in groups]).T
    weights = np.array(list(map(len,groups.values())),np.int16)
    tags = np.array(base)[unique].T
    joint = Counter()
    seen_heads = Counter()
    seen_81 = Counter()
    orders = itertools.permutations(DK['D9'][74:])
    for batch in itertools.batched(orders,512):
        positions = []
        for wanted in batch:
            d = list(range(83))
            for j,g in enumerate(reversed(wanted)):
                z = d.index(g)
                assert z<=82-j
                d[z],d[82-j] = d[82-j],g
            assert tuple(d[74:])==wanted
            seen_heads[tuple(d[:74])]+=1
            seen_81[d.index(81)]+=1
            positions.append(L.inv(d))
        pos = np.array(positions,np.int16).T.copy()
        tally = []
        for f in (2,3):
            loc = pos.copy()
            if f==3:
                loc[[0,66]]=loc[[66,0]]
                loc[[66,5]]=loc[[5,66]]
            else:
                loc[[0,5]]=loc[[5,0]]
            r1,r2,r3 = (loc[t] for t in tags)
            value = (r2-r1)%82*82 + (r3-r2)%82
            same = value[ix]==value[iy]
            tally.extend(((same*weights[:,None]).sum(0),same.sum(0)))
        joint.update(map(tuple,np.array(tally).T.tolist()))
    expected = get('orders')
    assert [list(k)+[v] for k,v in sorted(joint.items())]==expected['F2_F3_joint']
    assert [seen_81[k] for k in expected['vacant']]==expected['occupancy']
    assert len(seen_heads)==720 and set(seen_heads.values())=={504}
    return sum(joint.values())


def verify_power():
    # Follow-ups 7,8 use scalar sorted samples. Replay with a training CDF and threshold arrays.
    rep = np.load(TMP/'reproduce.npz')
    alloc = np.load(TMP/'allocation.npz')
    rr = get('reproduce')['results']['KR']
    ar = get('allocation')['results']
    obs = get('target')
    eye = np.array([obs['eyes'][n]['counts'] for n in READ])
    def lookup(cal):
        mats = {(l,f):build(cal[l,f])[0] for l in range(2) for f in range(3)}
        def p(rows):
            z = []
            for j,f in enumerate(FRAMES):
                p0 = []
                for l in range(2):
                    t = mats[l,f]
                    x = rows[...,j,0]
                    y = rows[...,j,1]
                    p0.append(np.where(x<0,0,t[x.clip(0,len(t)-1),y.clip(0,t.shape[1]-1)]))
                z.append(np.maximum(*p0))
            return np.stack(z,axis=-1)
        return p
    base = lookup(rep['draw'])
    def flags(t, rows):
        return (t(rows).max(-1)<=125).sum(-1)
    for cal,own,rec,key in [(rep['draw'],rep['own'],rr,'eye'),
                            (alloc['cal'][0],alloc['own'][0],ar['frequency'],'num'),
                            (alloc['cal'][1],alloc['own'][1],ar['random'],'num')]:
        t = lookup(cal)
        assert t(eye).tolist()==rec[key]
        assert flags(t,own).tolist()==rec['own']
        assert flags(t,rep['n3'])==rec['n3']
        assert flags(t,np.load(TMP/'exact.npy'))==rec['matched']
        if key=='num':
            assert flags(base,own).tolist()==rec['independent_rule']
    # K or R only reference tails, direct comparisons rather than binned search.
    for j,key in enumerate(('K','R')):
        rec = get('reproduce')['results'][key]
        for r,f in enumerate(FRAMES):
            val = rep['draw'][:,f,10000:,j]
            assert 1+(val<=eye[r,j]).sum(1).max()==rec['eye'][r]
    return [rr['raw'],ar['frequency']['max_num'],ar['random']['max_num']]


if __name__ == '__main__':
    t0 = time.perf_counter()
    a = verify_power()
    b = every_order()
    output('audit',dict(orders=b,max_num=a,seconds=time.perf_counter()-t0))
    print(a,b,time.perf_counter()-t0)
