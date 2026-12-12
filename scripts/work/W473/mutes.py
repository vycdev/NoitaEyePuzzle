"""Reused right flank labels, preserving the literal opening tree."""
import time
import json
from itertools import chain,combinations
from collections import Counter,defaultdict
from fractions import Fraction
import header as h
import tree


def scores(rows,depth,frames):
    right = [r[k] for r,k in zip(rows,depth)]
    elsewhere = Counter(chain.from_iterable(rows))-Counter(right)
    hist = Counter(right)
    pairs = sum(n*(n-1)//2 for n in hist.values())
    copy = sum(x in frames for x in right)
    confined = sum(elsewhere[x]==0 for x in right)
    total = sum(elsewhere[x] for x in right)
    return [pairs,copy,confined,-total]


def replay(rows,depth,frames):
    slots = [r[k] for r,k in zip(rows,depth)]
    rest = [t for r,k in zip(rows,depth) for i,t in enumerate(r) if i!=k]
    pairs = 0
    for i,j in combinations(range(len(rows)),2):
        if rows[i][:depth[i]]==rows[j][:depth[j]]:
            assert slots[i]!=slots[j]
        elif slots[i]==slots[j]:
            pairs += 1
    assert scores(rows,depth,frames)==[pairs,sum(x in frames for x in slots),
            sum(x not in rest for x in slots),-sum(rest.count(x) for x in slots)]


def rank(samples):
    n = len(samples)
    best = [None]*n
    for col in zip(*samples):
        t = sum(col)
        v = n*sum(x*x for x in col)-t*t
        z = {x: Fraction((n*x-t)*abs(n*x-t),v) if v else Fraction(0) for x in set(col)}
        for i,x in enumerate(col):
            if best[i] is None or z[x]>best[i]:
                best[i] = z[x]
    return sum(k>=best[0] for k in best)/n


def reference(rows,depth,frames,fixed,arm,n):
    target = tree.distances(rows)
    samples = [scores(rows,depth,frames)]
    for i in range(n):
        g = h.rng(arm,i)
        while True:
            q = h.shuffled(rows,g,fixed)
            if tree.distances(q)==target:
                break
        if i<5:
            replay(q,depth,frames)
        samples.append(scores(q,depth,frames))
    return dict(observed=samples[0],tail=rank(samples),
                hist=[Counter(s) for s in zip(*samples[1:])])


def main():
    start = time.perf_counter()
    tiny = [(66,5,0,8),(66,5,1,7),(66,5,0,9),(66,5,1,8)]
    assert scores(tiny,[3]*4,[8])==[1,2,4,0]
    replay(tiny,[3]*4,[8])
    rows,masks,frames = h.inputs()
    depth = list(map(max,h.heads(rows)))
    replay(rows,depth,frames)
    fixed = [set(range(k)) for k in depth]
    protected = [f|m for f,m in zip(fixed,masks)]
    assert all(k not in m for k,m in zip(depth,masks))
    out = {}
    for arm,sites in [('mute',fixed),('muteA',protected)]:
        out[arm] = reference(rows,depth,frames,sites,arm,1999)
        print(arm,out[arm]['observed'],out[arm]['tail'],flush=True)
    groups = defaultdict(list)
    for j,(r,k) in enumerate(zip(rows,depth)):
        groups[r[:k]].append(j)
    target = tree.distances(rows)
    flags = 0
    for i in range(128):
        g = h.rng('mutePlant',i)
        while True:
            q = h.shuffled(rows,g,fixed)
            if tree.distances(q)==target:
                break
        q = list(map(list,q))
        for group in groups.values():
            for j,x in zip(group,g.sample([200,201,202],len(group))):
                q[j][depth[j]]=x
        assert tree.distances(q)==target and scores(q,depth,frames)[2]==9
        flags += reference(q,depth,frames,fixed,f'muteRef{i}',99)['tail']<=.05
    out.update(flags=flags,seconds=time.perf_counter()-start)
    print(flags,out['seconds'])
    (h.OUT/'mutes.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
