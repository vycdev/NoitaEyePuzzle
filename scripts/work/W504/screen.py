"""Reproduce the W504 panel-vote screen, including paired controls."""
import sys, json, time, random, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
from bisect import bisect_right

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / x) for x in ('W346','W471')]
from controls import (PANELS, load_atlas, load_corpus, protected_positions,
                      free_intervals, no_doubles)
from match import prev

OUT = HERE.parents[2] / 'results/work/W504'
W = (18,24,28)
ARMS = ('full','residual')


def rng(arm, k):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W504|{arm}|{k}'.encode()).digest(),'big'))


def code(word):
    d = {}
    return bytes(d.setdefault(x,len(d)) for x in word)


def bij(a,b):
    f,g = {},{}
    return len(a)==len(b) and all(f.setdefault(x,y)==y and g.setdefault(y,x)==x
                                 for x,y in zip(a,b))


def inputs():
    raw = load_corpus()
    d = {v:i for i,v in enumerate(sorted(set().union(*raw)))}
    rows = tuple(bytes(d[x] for x in row) for row in raw)
    atlas = load_atlas()[0]
    for (i,s,e),(j,t,f) in atlas.values():
        assert bij(rows[i][s:e],rows[j][t:f])
    return rows,atlas,([set(range(24)) for row in rows],protected_positions(rows,atlas))


def places(rows,mask,w):
    return [(i,s) for i,(row,m) in enumerate(zip(rows,mask))
            for a,b in free_intervals(len(row),m) for s in range(a,b-w+1)]


def score(hits,w):
    last = {}
    n = 0
    for i,s in hits:
        if s >= last.get(i,0):
            last[i] = s+w
            n += 1
    return len(last),n


def dp(hits,w):
    ends = []
    best = [0]
    for i,s in hits:
        k = bisect_right(ends,(i,s))
        best.append(max(best[-1],1+best[k]))
        ends.append((i,s+w))
    return len(set(i for i,s in hits)),best[-1]


def scan(rows,mask,w,starts,minimum=5):
    groups = defaultdict(list)
    for i,s in starts:
        word = rows[i][s:s+w]
        if w-len(set(word)) >= minimum:
            groups[code(word)].append((i,s))
    # Independently slice each suffix's distance tape and reset outside links.
    check = defaultdict(list)
    n = 0
    for i,row in enumerate(rows):
        tape = prev(row)
        for end in range(24+w,len(row)+1):
            s = end-w
            if not mask[i].isdisjoint(range(s,end)):
                continue
            n += 1
            gaps = tape[s:end]
            if sum(0 < g <= k for k,g in enumerate(gaps)) >= minimum:
                check[bytes(g if g<=k else 0 for k,g in enumerate(gaps))].append((i,s))
    assert n==len(starts) and sorted(check.values())==sorted(groups.values())
    counts = Counter()
    best,key = (0,0),b''
    for shape,hits in groups.items():
        val = score(hits,w)
        assert val==dp(hits,w)
        counts[val]+=1
        if val>best or (val==best and shape<key):
            best,key = val,shape
        assert all(bij(shape,rows[i][s:s+w]) for i,s in hits)
    return best,key,groups.get(key,[]),counts


def draw(rows,masks,r,plants=None):
    out = []
    for i,(row,m) in enumerate(zip(rows,masks)):
        free = [j for j in range(len(row)) if j not in m]
        base = [row[j] for j in free]
        x = bytearray(row)
        plant = (plants or {}).get(i)
        if plant:
            s,shape = plant
            rest = [j for j in free if not s<=j<s+len(shape)]
            assert len(rest)==len(free)-len(shape)
            hist = Counter(base)
        while True:
            vals = base.copy()
            if plant:
                labels = list(hist)
                r.shuffle(labels)
                order = []
                for v in sorted(set(shape),key=lambda v:(-shape.count(v),v)):
                    y = next(y for y in labels if hist[y]>=shape.count(v))
                    labels.remove(y)
                    order.append((v,y))
                table = dict(order)
                for k,v in enumerate(shape):
                    x[s+k]=table[v]
                    vals.remove(table[v])
            r.shuffle(vals)
            for j,y in zip(rest if plant else free,vals):
                x[j]=y
            if no_doubles(x):
                break
        assert sorted(x)==sorted(row) and all(row[j]==x[j] for j in m)
        out.append(bytes(x))
    return tuple(out)


def control(rows,masks,eligible,arm,k):
    r = rng(arm,k)
    if arm.endswith('blank'):
        return draw(rows,masks,r)
    panels = r.sample(list(eligible),4)
    shapes = []
    for _ in range(2 if arm.endswith('pairs') else 1):
        a = list(range(18))+list(range(6))
        while True:
            r.shuffle(a)
            if no_doubles(a) and code(a) not in shapes:
                break
        shapes.append(code(a))
    plants = {i:(r.choice(eligible[i]),shapes[(j//2)%len(shapes)])
              for j,i in enumerate(panels)}
    packet = draw(rows,masks,r,plants)
    for i,(s,shape) in plants.items():
        part = packet[i][s:s+24]
        assert bij(shape,part) and len(set(part))==18
        broken = bytearray(part)
        j = next(j for j,v in enumerate(part) if v in part[:j])
        broken[j] = next(v for v in range(83) if v not in part)
        assert not bij(shape,broken) and code(broken)!=shape
    return packet


def holm(ps):
    adj = [0]*len(ps)
    last = 0
    for j,k in enumerate(sorted(range(len(ps)),key=ps.__getitem__)):
        last = max(last,min(1,(len(ps)-j)*ps[k]))
        adj[k]=round(last,10)
    return adj


def describe(rows,atlas,masks,res,w,n):
    val,shape,hits,counts = res
    legs = {}
    pairs = {}
    for i,s in hits:
        legs[f'{PANELS[i]}@{s}'] = [pid for pid,pair in atlas.items()
            if any(i==p and a<=s and s+w<=b for p,a,b in pair)]
    for (i,s),(j,t) in combinations(hits,2):
        if i==j:
            continue
        assert bij(rows[i][s:s+w],rows[j][t:t+w])
        pairs[f'{PANELS[i]}@{s}/{PANELS[j]}@{t}'] = [
            pid for pid,pair in atlas.items() for (p,a,b),(q,c,d) in (pair,pair[::-1])
            if (i,j)==(p,q) and s-a==t-c and a<=s and s+w<=b]
    return dict(n=n,eligible=
                sum(w-len(set(rows[i][s:s+w]))>=5 for i,s in places(rows,masks,w)),
                score=val,shape=list(shape),legs=legs,pairs=pairs,
                groups={str(k):v for k,v in sorted(counts.items())})


def main():
    start = time.perf_counter()
    rows,atlas,masks = inputs()
    starts = [[places(rows,m,w) for w in W] for m in masks]
    eligible = defaultdict(list)
    for i,s in starts[1][1]:
        hist = Counter(v for k,v in enumerate(rows[i]) if k not in masks[1][i])
        if len(hist)>=18 and sum(n>=2 for n in hist.values())>=6:
            eligible[i].append(s)
    assert len(eligible)==5

    def tests(x,h):
        return [scan(x,masks[h],w,p) for w,p in zip(W,starts[h])]

    refs = []
    for h,arm in enumerate(ARMS):
        samples = [[item[0] for item in tests(draw(rows,masks[h],rng(arm,k)),h)]
                   for k in range(999)]
        refs.extend(Counter(col) for col in zip(*samples))

    def grade(x):
        runs = tests(x,0)+tests(x,1)
        ps = [(1+sum(n for v,n in hist.items() if v>=item[0]))/1000
              for hist,item in zip(refs,runs)]
        return runs,ps,holm(ps)

    result = dict(null=[{str(k):v for k,v in sorted(c.items())} for c in refs],C={})
    for h,arm in enumerate(ARMS):
        sl = slice(3*h,3*h+3)
        for kind in ('pos','pairs','blank'):
            name = arm+'-'+kind
            records = []
            for k in range(24):
                x = control(rows,masks[h],eligible,name,k)
                runs,p,q = grade(x)
                scores = [item[0] for item in runs[sl]]
                hits = [v[0]>=4 and a<=.05 for v,a in zip(scores,q[sl])]
                strict = any(v[0]>=4 and a*6<=.05 for v,a in zip(scores,p[sl]))
                if kind=='pos':
                    assert scores[1][0]>=4
                records.append([scores,hits,strict])
            tally = [sum(any(t[1]) for t in records),sum(t[2] for t in records)]
            result['C'][name]=dict(tally=tally,records=records)
            print(name,tally,flush=True)
    runs,p,q = grade(rows)
    result.update(p=p,holm=q,eye=[describe(rows,atlas,masks[j//3],item,W[j%3],
                        len(starts[j//3][j%3])) for j,item in enumerate(runs)],
                  seconds=time.perf_counter()-start)
    (OUT/'screen.json').write_text(json.dumps(result,indent=1)+'\n')
    print(result['eye'],p,q,result['seconds'])


if __name__=='__main__':
    main()
