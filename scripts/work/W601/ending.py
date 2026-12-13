"""Erase any subset of training, preserving the complete printed final clause."""
from collections import Counter
import json,time
from signs import OUT,menu,base,rng


def evaluate(t,spans,x,end,free):
    last = spans[-1][0]
    assert base.pairs_ok(t[last:],x[end:end+len(t)-last])
    slots = spans[:-1]
    lut = {}
    for k,c in enumerate(t[last:]):
        pair = c,x[end+k]
        lut[pair] = lut.get(pair,0)|(1<<k)
    masks = []
    for a,b in slots:
        lower = 1+a if free else end-last+a
        upper = end-last+a
        d = {}
        for i in range(lower,upper+1):
            mask = 0
            for key in zip(t[a:b],x[i:i+b-a]):
                mask |= lut.get(key,0)
            d[i] = mask
        masks.append(d)
    hist = Counter()
    best = None
    def visit(j,path,bit,lower):
        nonlocal best
        if j==len(slots):
            score = bin(bit).count('1')
            hist[score]+=1
            if best is None or score>best[0]:
                best = [score,path,[k for k in range(len(t)-last) if (bit>>k)&1]]
            return
        a,b = slots[j]
        for i,mask in masks[j].items():
            if i>=lower:
                visit(j+1,path+[i],bit|mask,i+b-a)
    visit(0,[],0,1)
    # Independent route, build backwards. Only the latest possible start
    # matters for each set when adding another sign before the suffix.
    states = {frozenset():end}
    for a,b in reversed(slots):
        nxt = {}
        for known,before in states.items():
            for i in (range(before-(b-a),0,-1) if free else [end-last+a]):
                covered = known.union(k for k in range(len(t)-last) if
                    any(t[a+j]==t[last+k] and x[i+j]==x[end+k] for j in range(b-a)))
                if covered not in nxt:
                    nxt[covered] = i
                nxt[covered] = max(nxt[covered],i)
        states = nxt
    assert best[0]==max(map(len,states)) and frozenset(best[2]) in states
    return hist,best


def plants():
    for num,(_,t,spans) in enumerate(menu(),1):
        for free in [False,True]:
            if free and '#' in t:
                continue
            r = rng('ending',num)
            z = r.sample([i for i in range(83) if i!=66],len(set(t))+4)
            names = dict(zip(dict.fromkeys(t),z))
            x = [66]
            for j,(a,b) in enumerate(spans):
                if j and free:
                    x.extend(z[-j:])
                if j and '#' in t:
                    x.append(names['#'])
                end = len(x)
                x.extend(names[c] for c in t[a:b])
            assert base.legal(x)
            h,best = evaluate(t,spans,x,end,free)
            m = spans[-1][0]
            assert best[0]==sum(c in t[:m] for c in t[m:])


if __name__=='__main__':
    start = time.monotonic()
    plants()
    xs = base.inputs()
    out = {}
    for free in (False,True):
        rows = []
        allcounts = Counter()
        for key,t,spans in menu():
            if free and '#' in t:
                continue
            m = spans[-1][0]
            for p,x in zip(base.names,xs):
                for i in range(m+1,len(x)-len(t)+m+1):
                    if base.pairs_ok(t[m:],x[i:i+len(t)-m]):
                        counts,best = evaluate(t,spans,x,i,free)
                        rows.append([key,p,i,counts,best])
                        allcounts.update(counts)
        print(free,len(rows),allcounts,max(r[4][0] for r in rows))
        out['free' if free else 'fixed']=rows
    (OUT/'ending.json').write_text(json.dumps(out))
    print(time.monotonic()-start)
