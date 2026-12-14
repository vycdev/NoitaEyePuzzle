"""Small common denominators and distinct held labels on concrete paths."""
from collections import Counter

from fractions import Fraction as F
import json
from math import gcd

from base import A, P, S, OUT, Budget, save, sampler, LIMIT
from audit import audit, SIZES


def sequence(pt):
    read = sampler(83,pt)
    inv = pow(A,-1,P)
    x = S
    while True:
        yield read(x)
        x = x*inv%P


def recency(pt,depth=82):
    # For arbitrary holds all depths at one boundary fit in a small integer.
    order = list(range(83))
    last = [-1]*83
    reachable = [1]
    edges = [None]
    first = {}
    pending = 0
    for f,j in enumerate(sequence(pt),1):
        order.remove(j)
        order.append(j)
        if last[j]>=0 and reachable[last[j]]:
            pending -= 1
        if reachable[-1]:
            pending += 1
        last[j] = f-1
        a,b = last[order[2]],last[order[1]]
        choices = (1<<order[0])|(1<<order[1])
        new = ((reachable[a] if a>=0 else 0)|(reachable[b] if b>=0 else 0))<<1
        if f > LIMIT and reachable[f-LIMIT-1] and f-LIMIT-1 in last:
            raise TimeoutError('row cap')
        reachable.append(new)
        edges.append((a,b,choices))
        if new and new.bit_length()-1 > len(first):
            k = new.bit_length()-1
            first[k] = f
            if k == depth:
                break
        if not pending and not new:
            break
    return first,edges,reachable


def trace(first,edges,reach):
    k = len(first)
    f = first.get(k,0)
    out = []
    while k:
        a,b,opts = edges[f]
        if a>=0 and (reach[a]>>(k-1))&1:
            e,mask = a,opts
        else:
            assert b>=0 and (reach[b]>>(k-1))&1
            e = b
            mask = ((1<<83)-1)^opts
        out.append(dict(length=f-e,hold=(mask & -mask).bit_length()-1,
                        mask=hex(mask),predecessor=S*pow(A,-f,P)%P))
        f,k = e,k-1
    assert f == 0
    return out[::-1]


def intervals(pt,depth=82):
    # No recency ranks. For each end extend through the previous terminal.
    a,b = map(F,pt)
    den = a.denominator*b.denominator
    mult,off = int((82+a)*den),int(b*den)*P
    cache = {}
    xs = []
    prev = {0}
    out = {}
    for k in range(1,depth+1):
        nxt = set()
        for e in prev:
            if e not in cache:
                while len(xs) <= e+LIMIT:
                    x = S*pow(A,-len(xs),P)%P
                    xs.append((mult*x+off)//(den*P))
                final = xs[e]
                seen = {final}
                valid = []
                for f in range(e+1,e+LIMIT+1):
                    if len(seen) in (81,82):
                        valid.append(f)
                    if xs[f] == final:
                        break
                    seen.add(xs[f])
                    if len(seen)>82:
                        break
                else:
                    raise TimeoutError('row cap')
                cache[e] = valid
            nxt.update(cache[e])
        if not nxt:
            break
        out[k] = min(nxt)
        prev = nxt
    return out


def matching(rows):
    # Augmenting paths. If incomplete, return a Hall obstruction.
    owners = {}
    def place(i,seen):
        mask = int(rows[i]['mask'],16)
        for h in range(83):
            if (mask>>h)&1 and h not in seen:
                seen.add(h)
                if h not in owners or place(owners[h],seen):
                    owners[h] = i
                    return True
        return False

    for j in range(len(rows)):
        seen = set()
        if not place(j,seen):
            group = [j]+sorted(owners[h] for h in seen)
            union = 0
            for i in group:
                union |= int(rows[i]['mask'],16)
            assert union == sum(1<<h for h in seen) and len(group)>len(seen)
            return dict(obstruction=group,neighbours=sorted(seen))
    assert len(owners)==len(rows)
    holds = [h for i,h in sorted((i,h) for h,i in owners.items())]
    return dict(holds=holds)


def inspect(rows,pt):
    check = {}
    for k in SIZES:
        if len(rows)<k:
            continue
        selected = rows[:k]
        pred = selected[-1]['predecessor']
        physical = audit(pred,83,pt,selected,True)
        distinct = matching(selected)
        if 'holds' in distinct:
            replacement = [dict(r,hold=h) for r,h in zip(selected,distinct['holds'])]
            audit(pred,83,pt,replacement,True)
        check[k] = dict(replay=physical,matching=distinct)
    return check


def run():
    b = Budget()
    w = json.loads((OUT/'chain.json').read_text())['witness']
    initial = inspect(w['backwards'],w['point'])
    record = []
    top = 0
    levels = Counter()
    count = 0
    for d in range(1,65):
        for i in range(d+1):
            for j in range(d-i+1):
                if gcd(i,j,d)!=1:
                    continue
                count += 1
                pt = (F(i,d),F(j,d))
                first,edges,reach = recency(pt)
                assert intervals(pt) == first
                levels[len(first)] += 1
                if len(first)>top:
                    top = len(first)
                    rows = trace(first,edges,reach)
                    record.append(dict(triple=[d,i,j],index=count,depth=top,backwards=rows,
                                       checks=inspect(rows,pt)))
                    print('record',d,i,j,top,count,b.report(),flush=True)
                b.check()
                if top==82:
                    break
            if top==82:
                break
        if top==82:
            break
    save('simple',dict(original=initial,records=record,counts=levels,points=count,resources=b.report()))
    print(levels,b.report())


if __name__ == '__main__':
    run()
