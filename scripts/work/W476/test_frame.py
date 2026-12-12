"""Exact simultaneous permutation tests for frame partitions."""
from collections import Counter
import hashlib
from itertools import combinations, permutations
import json
from math import fsum, log2, sqrt
from random import Random
from time import perf_counter

from inputs import inputs, OUT, PANELS

I = tuple(range(9))
PAIRS = list(combinations(I, 2))
EPS = 1e-12


def seed(arm, case):
    return Random(int.from_bytes(hashlib.sha256(f"W476|{arm}|{case}".encode()).digest(), "big"))


def draw(frames,b,d,k,arm="plant",odds=3,common=False):
    rng = seed(arm,k)
    values = sorted({x[d] for x in frames})
    favored = {v:set(rng.sample(range(83),41)) for v in values}
    packet = []
    for frame,body in zip(frames,b):
        subset = favored[values[0] if common else frame[d]]
        pool = list(range(83)) + sorted(subset)*(odds-1)
        seq = body[:24]
        while len(seq)<len(body):
            x = rng.choice(pool)
            if x!=seq[-1]:
                seq.append(x)
        packet.append(seq)
    return packet


def entropy(count):
    n = sum(count)
    return -fsum((x/n)*log2(x/n) for x in count if x)


def distances(b,w):
    result = []
    for h in range(2):
        c = [Counter(row[t] for t in a[h]) for row,a in zip(b,w)]
        hist = [[x[j]/len(u[h]) for j in range(83)] for x,u in zip(c,w)]
        H = list(map(entropy,hist))
        result.append([sqrt(max(0,entropy([x+y for x,y in zip(hist[i],hist[j])]) -
                                (H[i]+H[j])/2)) for i,j in PAIRS])
    return result


def group(labels):
    return tuple(i for i,(a,b) in enumerate(PAIRS) if labels[a]==labels[b])


def orbit(frames):
    # All panels have support. Eligibility therefore cannot change.
    columns = [x for x in zip(*frames) if 2 <= len(group(x)) <= 34]
    assert len(columns)==3 and columns==list(zip(*frames))[:3]
    cache = [{} for _ in columns]
    counts = [Counter(),Counter()]
    for p in permutations(I):
        keys = []
        for col,table in zip(columns,cache):
            labels = tuple(map(col.__getitem__,p))
            if labels not in table:
                table[labels] = group(labels)
            keys.append(table[labels])
        key = tuple(keys)
        counts[0][key]+=1
        if all(i%2==j%2 for i,j in enumerate(p)):
            counts[1][key]+=1
    assert [sum(c.values()) for c in counts] == [362880,2880]
    return counts


def contrast(ds,g):
    totals = []
    for row in ds:
        within = fsum(row[j] for j in g)
        totals.append((fsum(row)-within)/(len(row)-len(g))-within/len(g))
    return totals


def calibration(scores,den):
    # Inclusive upper ranks at every atom. Returning ties together is conservative.
    used = flagged = 0
    for v,n in sorted(scores.items(),reverse=True):
        used+=n
        if used*20<=den:
            flagged=used
    assert used==den and flagged*20<=den
    return dict(atoms=len(scores),flagged_upper_bound=flagged)


def score(ds,counts,calibrate=False):
    base = next(iter(counts[0]))
    unique = {g for key in counts[0] for g in key}
    table = {g:contrast(ds,g) for g in unique}
    mins = {g:min(x) for g,x in table.items()}
    T = max(map(mins.get,base))
    result = dict(contrasts=[table[g] for g in base],T=T,
                  winners=[i for i,g in enumerate(base) if mins[g]>=T-EPS])
    tails = []
    for name,c in zip(("all","side"),counts):
        dist = Counter()
        for key,n in c.items():
            dist[max(map(mins.get,key))]+=n
        den = sum(c.values())
        num = sum(n for x,n in dist.items() if x>=T-EPS)
        tails.append(num/den)
        result[name] = dict(num=num,den=den,p=num/den)
        if calibrate:
            result[name].update(calibration(dist,den))
    result["detect"] = T>EPS and max(tails)<=.05
    return result


if __name__=="__main__":
    start = perf_counter()
    f,b,w = inputs()
    assert all(all(x) for x in w)
    counts = orbit(f)
    # Right relabeling within the frame strata leaves assignment multiplicities invariant.
    q = (4,7,0,1,6,3,8,5,2)
    assert counts == orbit([f[i] for i in q])
    ds = distances(b,w)
    eye = score(ds,counts,True)
    print(eye,flush=True)
    plants = []
    for k in range(24):
        case = draw(f,b,k%3,k)
        plants.append(score(distances(case,w),counts,True))
    print(sum(x["detect"] for x in plants))
    data = dict(frames=f,panels=PANELS,lengths=list(map(len,b)),support=[list(map(len,x)) for x in w],
                pairs=PAIRS,distances=ds,eye=eye,plants=plants,seconds=perf_counter()-start)
    print(data["seconds"])
    path = OUT/"primary.json"
    if path.exists():
        prior = json.loads(path.read_text())
        assert all(prior[k]==v for k,v in json.loads(json.dumps(data)).items() if k!="seconds")
    else:
        path.write_text(json.dumps(data,indent=2)+"\n")
