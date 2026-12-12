"""Necessary constraints from repeated cards, with no search over decks."""
from collections import Counter, defaultdict
from functools import lru_cache
from capacity import ARMS, step, frames, traced, product, permutations
from trial import MENU, OUT, inputs, json, time, ABC, direct, verse

@lru_cache(None)
def possibilities(n,a,phase,gap):
    # Current position of the returning card after the previous promotion.
    pos = {0}
    for t in range(phase,phase+gap):
        d = step(list(range(n)),a,t)
        pos = {d.index(x) for x in pos}
        if t<phase+gap-1:
            pos = {y for x in pos for y in (x,x+1) if 0<y<n}
    return frozenset(pos)

@lru_cache(None)
def reverse_check(n,a,phase,gap):
    # Propagate endpoint masks back through all moves.
    w,b,_ = a
    masks = [1<<i for i in range(n)]
    for t in reversed(range(phase,phase+gap)):
        if t!=phase+gap-1:
            masks = [(masks[i] if i else 0)|(masks[i+1] if i+1<n else 0)
                     for i in range(n)]
        for op in reversed(w if b else w[t%4]):
            if op=='W': masks = masks[-1:]+masks[:-1]
            elif op=='S': masks = masks[1:]+masks[:1]
            elif op=='D': masks.reverse()
            else: masks[0],masks[1] = masks[1],masks[0]
    return frozenset(i for i in range(n) if (masks[0]>>i)&1)

def returns(row,a,n):
    last = {}
    for i,x in enumerate(row):
        if x in last:
            j = last[x]
            args = n,a,(j+1)%4,i-j
            dom = possibilities(*args)
            assert dom==reverse_check(*args)
            yield i,dom
        last[x] = i

def tiny():
    count = 0
    for a in ARMS:
        if not a[2]: continue
        for start in permutations(range(4)):
            for ranks in product(range(4),repeat=4):
                d = list(start)
                row = []
                for i,p in enumerate(ranks):
                    d = step(d,a,i)
                    row.append(d[p])
                    d.insert(0,d.pop(p))
                assert all(ranks[i] in dom for i,dom in returns(row,a,4))
                count += 1
    return count

def bound(rows,a,plain,shared):
    if a[2]:
        domains = [(dom,j,i) for j,row in enumerate(rows) for i,dom in returns(row,a,83)]
        used = set()
        witnesses = []
        for dom,j,i in sorted(domains,key=lambda x:(max(x[0]),len(x[0]),x[1],x[2])):
            assert plain is None or plain[j][i] in dom
            if used.isdisjoint(dom):
                used.update(dom)
                witnesses.append([j,i,sorted(dom)])
        stats = [len(witnesses),sum(min(d)>=30 for d,_,_ in domains),
                 sum(min(d)>=30 and max(d)<68 for d,_,_ in domains)]
    else:
        T = max(map(len,rows))
        path = frames(83,a,T)
        assert path==traced(83,a,T)
        groups = defaultdict(Counter)
        for j,row in enumerate(rows):
            for i,v in enumerate(row):
                groups[0 if shared else j,tuple(path[i])][v] += 1
        stats = [max(map(len,groups.values()))]+[
            sum(sum(sorted(g.values(),reverse=True)[k:]) for g in groups.values()) for k in (30,45)]
        witnesses = []
    if plain is None: return stats,witnesses
    flat = [p for row in plain for p in row]
    assert stats[0]<=len(set(flat)) and stats[1]<=sum(p>=30 for p in flat)
    assert stats[2]<=sum(30<=p<68 for p in flat)
    return stats,witnesses

def run():
    start = time.perf_counter()
    assert [i for i,c in enumerate(ABC) if c.isalpha() or c==' ']==list(range(30))+list(range(68,83))
    count = tiny()
    k = [list(map(ABC.index,verse(book,s))) for book,s in
         [('english_pg5186','In primeval times'),('finnish_pg7000','Mieleni minun')]]
    for a in ARMS:
        synth = [direct(row,a,True) for row in k]
        for shared in (True,False):
            assert bound(synth,a,k,shared)[0][1:]==[0,0]
    _,_,rows = inputs()
    out = []
    for a in ARMS:
        # Validate inequalities against known fixed-deck positions without rendering text.
        plain = [direct(row,a) for row in rows] if a in MENU else None
        both,wit = bound(rows,a,plain,True)
        separate,_ = bound(rows,a,plain,False)
        out.append(dict(arm=a,shared=both,separate=separate,witness=wit))
        if a in MENU: print(a,both,separate)
    for feedback in (True,False):
        for mode in ('shared','separate'):
            seq = [r[mode] for r in out[:-1] if r['arm'][2]==feedback]
            print(feedback,mode,[(min(x),max(x)) for x in zip(*seq)],sum(x[0]>30 for x in seq))
    data = dict(tiny=count,seconds=time.perf_counter()-start,rows=out)
    (OUT/'returns.json').write_text(json.dumps(data)+'\n')
    print(count,data['seconds'])

if __name__=='__main__': run()
