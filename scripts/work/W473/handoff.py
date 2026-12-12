"""One-time partner use and repeated initial draws."""
from collections import Counter
from itertools import chain,product
import json
import time
import header as h
import schedule
import branches
import tree


def arbitrary(rows,alphabet):
    out = {}
    for a in h.HEAD:
        out[a] = {b:t for b in alphabet if b!=a for t in [schedule.criterion(rows,a,b,False)] if not t['fail']}
    return out


def handoff(rows):
    symbols = set(chain.from_iterable(rows))-set(h.HEAD)
    supported = {x for x in symbols if sum(x in r for r in rows)>=3}
    by_sign = []
    for a in h.HEAD:
        weak = supported.copy()
        once = supported.copy()
        for r in rows:
            i = r.index(a)
            k = r.index(a,i+1) if r.count(a)>1 else len(r)
            counts = Counter(r[i+1:k])
            if k<len(r):
                weak.intersection_update(counts)
                once.intersection_update(counts)
            once.difference_update(x for x,n in counts.items() if n>1)
        # Replay using the first two occurrence clocks of each label.
        direct = [set(),set()]
        for x in supported:
            good = unique = True
            for r in rows:
                a2 = r.index(a,2) if a in r[2:] else len(r)
                b1 = r.index(x) if x in r else len(r)
                if b1>a2:
                    good = False
                    break
                if b1<len(r) and x in r[b1+1:a2]:
                    unique = False
            if good:
                direct[0].add(x)
                if unique:
                    direct[1].add(x)
        assert direct==[weak,once]
        by_sign.append([sorted(weak),sorted(once)])
    return [[(x,y) for x,y in product(l,r) if x!=y] for l,r in zip(*by_sign)]


def main():
    start = time.perf_counter()
    rows,masks,_ = h.inputs()
    alphabet = sorted(set(chain.from_iterable(rows)))
    for i in range(64):
        truth,arms = h.plant(rows,alphabet,i)
        assert all(truth in hits for hits in handoff(arms[0]))
        seq = (66,)*(2+i%4)+(5,66,5)
        packet = [seq[:k] for k in range(1,len(seq)+1)]
        assert not schedule.criterion(packet,66,5,False)['fail']
        assert schedule.criterion(packet+[seq[:-1]+(66,)],66,5,False)['fail']
    out = dict(arbitrary=arbitrary(rows,alphabet),eye=handoff(rows))
    print(out,flush=True)
    lengths = list(map(max,h.heads(rows)))
    fixed = [set(range(k)) for k in lengths]
    target = tree.distances(rows)
    parts = branches.segments(rows)
    for arm in ('N','tree','branchA'):
        hist = [Counter(),Counter()]
        for i in range(999):
            g = h.rng(arm,i)
            if arm=='branchA':
                q,_ = branches.sample(rows,masks,parts,lengths,target,arm,g)
            else:
                while True:
                    q = h.shuffled(rows,g,None if arm=='N' else fixed)
                    if arm=='N' or tree.distances(q)==target:
                        break
            for table,values in zip(hist,handoff(q)):
                table[len(values)]+=1
        raw = [(1+sum(c for n,c in table.items() if n>=len(eye)))/1000 for table,eye in zip(hist,out['eye'])]
        out[arm] = dict(hist=hist,raw=raw,holm=[min(1,max(min(raw)*2,t)) for t in raw])
        print(arm,raw)
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (h.OUT/'handoff.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
