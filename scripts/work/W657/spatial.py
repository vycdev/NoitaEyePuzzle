"""Preserve local order under dihedral or five-cell block transformations."""
import json
from time import monotonic
from collections import Counter
from screen657 import OUT, Test, P, rng, score, base
from exact import convolve, summary


def orbit(test,p):
    x = test.body[p]
    free = test.free[p]
    runs = test.runs[p]
    pool = tuple(x[i] for i in free)
    n = len(pool)
    images = Counter()
    hist = Counter()
    cuts = []
    for line in (pool,pool[::-1]):
        twice = line*2
        windows = []
        start = 0
        for a,b in runs:
            end = start+b-a
            if end-start>=5:
                windows.append((start,end,Counter(line[start:end])))
            start = end
        assert start==n
        record = []
        for j in range(n):
            word = twice[j:j+n]
            y = x.copy()
            for i,z in zip(free,word):
                y[i] = z
            images[word] += 1
            if base.legal(y):
                (_,_,s),(_,_,t) = windows
                h = sum(k in t for k in s)
                assert h**2==score(y,runs)
                assert h==len(set(y[runs[0][0]:runs[0][1]])&set(y[runs[-1][0]:runs[-1][1]]))
                hist[h*h] += 1
                record.append(h)
            else:
                record.append(None)
            for a,b,c in windows:
                v = twice[j+a]
                c[v] -= 1
                if not c[v]:
                    del c[v]
                c[twice[j+b]] += 1
        cuts.append(record)
    assert len(set(images.values()))==1
    return dict(cuts=cuts,orbit=len(images),stabilizer=images[pool],hist=hist,
                accepted=sum(hist.values()),stats=summary(hist,score(x,runs)))


def mc(hist,target):
    n = sum(hist.values())
    result = summary(hist,target)
    for k in ('lower','upper'):
        result[k] = (1+round(n*result[k]))/(n+1)
    return dict(stats=result,hist=hist)


def main():
    start = monotonic()
    t = Test()
    vals = t.tally(t.body)
    target = sum(vals.values())
    dihedral = {p:orbit(t,p) for p in t.active}
    total = convolve(row['hist'] for row in dihedral.values())
    dihedral['total'] = dict(stats=summary(total,target),den=sum(total.values()))
    print({p:row['stats'] for p,row in dihedral.items()},flush=True)
    locs = {p:[i for a,b in runs for i in range(a,b-4,5)] for p,runs in t.runs.items()}
    blocks = {p:[t.body[p][i:i+5] for i in starts] for p,starts in locs.items()}
    hists = {p:Counter() for p in P}
    totals,tries = Counter(),Counter()
    for case in range(9999):
        r = rng('blocks',case)
        z = 0
        for p in P:
            y = t.body[p].copy()
            units = blocks[p].copy()
            while True:
                tries[p] += 1
                r.shuffle(units)
                for i,block in zip(locs[p],units):
                    y[i:i+5] = block
                if base.legal(y):
                    break
            v = score(y,t.runs[p])
            if p in t.active:
                s,u = [set(y[a:b]) for a,b in t.runs[p] if b-a>=5]
                assert v==(len(s)+len(u)-len(s|u))**2
            hists[p][v] += 1
            z += v
        totals[z] += 1
    result = {p:mc(hists[p],vals[p]) for p in P}
    result['total'] = mc(totals,target)
    print(result['total']['stats'],result['E3']['stats'],tries)
    out = dict(dihedral=dihedral,blocks=result,tries=tries,locs=locs,seconds=monotonic()-start)
    (OUT/'spatial.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
