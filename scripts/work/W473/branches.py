"""Preserve repeated head segments but condition on their inventories only."""
from collections import Counter,defaultdict
import time
import json
import header as h
import departures as d
import tree


def segments(rows):
    grouped = defaultdict(list)
    for j,(r,ds) in enumerate(zip(rows,h.heads(rows))):
        for lo,hi in zip(ds,ds[1:]):
            grouped[lo,hi,r[:hi]].append(j)
    return [(lo,hi,group) for (lo,hi,_),group in grouped.items()]


def sample(rows, masks, parts, depths, target, arm, g):
    q = list(map(list,rows))
    tries = 0
    while True:
        tries += 1
        for lo,hi,group in parts:
            chunk = list(rows[group[0]][lo:hi])
            while True:
                g.shuffle(chunk)
                if all(x!=y for x,y in zip(chunk,chunk[1:])):
                    break
            for j in group:
                q[j][lo:hi] = chunk
        if arm != 'branchH':
            for j,(r,k,m) in enumerate(zip(rows,depths,masks)):
                free = [i for i in range(k,len(r)) if arm=='branch' or i not in m]
                values = [r[i] for i in free]
                while True:
                    g.shuffle(values)
                    for i,x in zip(free,values):
                        q[j][i] = x
                    if all(x!=y for x,y in zip(q[j][k:],q[j][k+1:])):
                        break
        if any(x==y for r in q for x,y in zip(r,r[1:])):
            continue
        if tree.distances(q)!=target:
            continue
        packet = tuple(map(tuple,q))
        assert list(map(max,h.heads(packet)))==depths
        assert all(sorted(r)==sorted(s) and s[:2]==h.HEAD for r,s in zip(rows,packet))
        for lo,hi,group in parts:
            assert all(sorted(rows[j][lo:hi])==sorted(packet[j][lo:hi]) for j in group)
        if arm!='branch':
            for r,s,k,m in zip(rows,packet,depths,masks):
                assert all(r[i]==s[i] for i in range(k,len(r)) if arm=='branchH' or i in m)
        return packet,tries


def main():
    start = time.perf_counter()
    rows,masks,_ = h.inputs()
    depths = list(map(max,h.heads(rows)))
    parts = segments(rows)
    target = tree.distances(rows)
    assert all(not any(0<=i<k for i in mask) for mask,k in zip(masks,depths))
    out = dict(parts=parts)
    scores,_ = d.best(rows,True)
    obs = [v for v,pairs in scores[:2]]
    assert min(v for v,pairs in scores[2:])>0
    pvals = []
    for arm in ('branch','branchA','branchH'):
        reference = []
        attempted = 0
        for i in range(1999):
            q,n = sample(rows,masks,parts,depths,target,arm,h.rng(arm,i))
            attempted += n
            b,_ = d.best(q,i<8)
            reference.append([v for v,pairs in b[:2]])
        raw = d.compare(obs,reference)['raw']
        pvals.extend((p,arm,j) for j,p in enumerate(raw))
        out[arm] = dict(raw=raw,holm=[None]*2,hist=[Counter(c) for c in zip(*reference)],tries=attempted)
        print(arm,out[arm],flush=True)
    adjusted = 0
    for i,(p,arm,j) in enumerate(sorted(pvals)):
        adjusted = max(adjusted,min(1,p*(6-i)))
        out[arm]['holm'][j] = adjusted
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (h.OUT/'branch.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
