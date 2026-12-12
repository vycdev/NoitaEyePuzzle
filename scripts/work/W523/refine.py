"""Non-fitting checks for declarations not rejected by the first-appearance bound."""
from capacity import ARMS, step, frames, traced, product, permutations
from trial import OUT, inputs, json, time, ABC, direct, inverse, verse
from functools import lru_cache
from collections import Counter

@lru_cache(None)
def possible(n,a,pal,gap):
    # Only for block schedules with feedback. Each previous card sits at d.index(0).
    d = step(list(range(n)),a,0)
    legal = set(pal)-{d.index(0)}
    pos = {0}
    for _ in range(gap-1):
        pos = {d.index(x) for x in pos}
        pos = {x+(p>x) for x in pos for p in legal if x!=p}
    forward = any(d.index(x) in legal for x in pos)
    # Backward from last read. A card at q>0 after promotion came from
    # q if the read was shallower or q-1 if the read reached q or deeper.
    w = a[0]
    def push(x):
        for op in w:
            if op=='D': x=n-1-x
            elif op=='A' and x<2: x=1-x
            elif op=='W': x=(x-1)%n
            elif op=='S': x=(x+1)%n
        return x
    allowed = set(pal)-{push(0)}
    good = {x for x in range(n) if push(x) in allowed}
    for _ in range(gap-1):
        pre = set()
        for q in good-{0}:
            if min(allowed)<q: pre.add(q)
            if max(allowed)>=q: pre.add(q-1)
        good = {x for x in range(n) if push(x) in pre}
    assert forward==(0 in good)
    return forward

def bad(row,n,a,pal):
    last = {}
    end = -1
    intervals = []
    for i,x in enumerate(row):
        if x in last and last[x]>=end and not possible(n,a,pal,i-last[x]):
            intervals.append([last[x]+1,i+1])
            end = i
        last[x] = i
    return intervals

def test():
    count = 0
    for a in ARMS:
        if not (a[1] and a[2] and a[0]): continue
        for seq in product(range(4),repeat=5):
            cards = []
            d = list(range(4))
            for p in seq:
                d = step(d,a,0)
                cards.append(d[p])
                d.insert(0,d.pop(p))
            if any(x==y for x,y in zip(cards,cards[1:])): continue
            for pal in ((0,1,2),(0,1,3)):
                for l,r in bad(cards,4,a,pal):
                    assert any(x not in pal for x in seq[l:r])
                count += 1
        for book,s in [('english_pg5186','In primeval times'),('finnish_pg7000','Mieleni minun')]:
            plain = list(map(ABC.index,verse(book,s)))
            row = direct(plain,a,True)
            # Partition at doubles so all claimed constraints hold on each fragment.
            start = 0
            for t in range(1,len(row)+1):
                if t==len(row) or row[t-1]==row[t]:
                    assert not bad(row[start:t],83,a,tuple(range(30)))
                    start = t
    return count

def hall(rows,a):
    T = max(map(len,rows))
    path = frames(83,a,T)
    domains = [(1<<83)-1]*83
    for row in rows:
        for i,v in enumerate(row):
            domains[v] &= sum(1<<p for p in path[i][:68])
    track = traced(83,a,T)
    for v in range(83):
        vals = set(range(83))
        for row in rows:
            for t,x in enumerate(row):
                if x==v: vals.difference_update(track[t][68:])
        assert sum(1<<p for p in vals)==domains[v]
    best = [0]
    for transpose in (False,True):
        if transpose:
            domains = [sum(1<<j for j,d in enumerate(domains) if (d>>i)&1) for i in range(83)]
        for mask in sorted({x|y for x in domains for y in domains}):
            inside = [i for i,d in enumerate(domains) if d&~mask==0]
            slots = [i for i in range(83) if (mask>>i)&1]
            deficit = len(inside)-len(slots)
            if deficit>best[0]: best = [deficit,transpose,inside,slots]
    return best

def aliases():
    groups = json.loads((OUT/'capacity.json').read_text())['groups']
    reps = [ARMS[g[0]] for g in groups]
    bins = Counter()
    # Select a common prefix. If decks first differ, one of at least two
    # differing cards will avoid the previous card.
    for i,a in enumerate(reps):
        for b in reps[:i]:
            for t in range(4):
                prefix = list(range(t))
                probe = next((prefix+[x] for x in range(83) if x!=(t-1 if t else 66)
                              and direct(prefix+[x],a)!=direct(prefix+[x],b)),None)
                if probe:
                    assert inverse(probe,a)==direct(probe,a)!=direct(probe,b)==inverse(probe,b)
                    bins[t+1] += 1
                    break
            else: raise AssertionError((a,b))
    return bins

def run():
    t0 = time.perf_counter()
    count = test()
    bins = aliases()
    old = json.loads((OUT/'windows.json').read_text())
    _,_,payload = inputs()
    pals = [tuple(map(ABC.index,old['palette'])),tuple(range(68))]
    out = []
    for a,prev in zip(ARMS,old['rows']):
        if 0 not in prev['bounds']: continue
        if a[2]:
            assert a[1]
            checks = [[bad(row,83,a,pal) for row in payload] for pal in pals]
            print(a,[sum(map(len,c)) for c in checks])
        else:
            assert prev['bounds'][0]>0
            checks = hall(payload,a)
            print(a,checks[0])
        out.append(dict(arm=a,checks=checks))
    data = dict(tiny=count,bins=bins,seconds=time.perf_counter()-t0,rows=out)
    (OUT/'refine.json').write_text(json.dumps(data)+'\n')
    print(count,bins,data['seconds'])

if __name__=='__main__': run()
