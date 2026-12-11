"""One statistic, refit on each shuffle. No Eye ciphertext."""
from collections import Counter
import json
import random
from time import perf_counter
from pathlib import Path
from plants import OUT, NAMES, L, generate


def geometry():
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    skip = {b:set() for b in NAMES}
    for r in atlas['rows']:
        for b,(i,j) in zip(r['bodies'],r['coordinates']):
            skip[b].update(range(i,j))
    assert {b:len(a) for b,a in skip.items()} == atlas['overlap']['unique_endpoint_coverage']
    return [sorted(set(range(24,n))-skip[b]) for b,n in zip(NAMES,L)]


FREE = geometry()
MID = [[i for i in row if i-1 in row and i+1 in row] for row in FREE]
START = [[i for i in row if (i+1)%26==0] for row in FREE]
T,H = [sum(map(len,part)) for part in (MID[:6], MID[6:])]


def top(side, base):
    counts = Counter(side)
    pair = sorted(counts, key=lambda x:(-counts[x],x))[:2]
    return pair, sum(counts[x]*T-base[x]*len(side) for x in pair)


def fit(rows, eligible):
    side = {}
    l, r = [0]*83, [0]*83
    for j in range(6):
        a = rows[j]
        for i in MID[j]:
            x,y,z = a[i-1:i+2]
            l[x] += 1
            r[z] += 1
            if y in eligible:
                if y not in side:
                    side[y] = ([],[])
                side[y][0].append(x)
                side[y][1].append(z)
    order = []
    for c,(left,right) in side.items():
        n = len(left)
        if n >= 4:
            u, g = top(left,l)
            v, h = top(right,r)
            # Round only to merge mathematically equal training fractions.
            order.append((-round((g+h)/n,10),c,u,v,n))
    return {c:(u,v,n) for _,c,u,v,n in sorted(order)[:5]}


def evaluate(rows, chosen):
    l, r = [0]*83, [0]*83
    exposure, starts, hits = [], 0, 0
    count = Counter()
    for j in range(6,9):
        a = rows[j]
        starts += sum(a[i] in chosen for i in START[j])
        for i in MID[j]:
            x,y,z = a[i-1:i+2]
            l[x] += 1
            r[z] += 1
            if y in chosen:
                if j not in exposure:
                    exposure.append(j)
                u,v,_ = chosen[y]
                count[y] += 1
                hits += (x in u)+(z in v)
    expected = sum(count[c]*(sum(l[x] for x in u)+sum(r[x] for x in v))
                   for c,(u,v,_) in chosen.items())
    delta = H*hits-expected
    return dict(exposed=len(exposure), starts=starts, hits=hits, held=count,
                excess=delta, score=max(0,delta) if not starts and len(exposure)>=2 else 0)


def shuffle(rows, rng):
    for a,idx in zip(rows,FREE):
        part = [a[i] for i in idx]
        rng.shuffle(part)
        for i,x in zip(idx,part):
            a[i] = x


def trial(rows, reserved, seed, low=1, high=12, null=shuffle):
    rng = random.Random(seed)
    whole = Counter(sum(rows,[]))
    eligible = {c for c,n in whole.items() if low<=n<=high}
    train = Counter(rows[j][i] for j in range(6) for i in MID[j])
    held = [Counter(rows[j][i] for i in MID[j]) for j in range(6,9)]
    result = dict(eligible=len(eligible), candidate=sum(train[c]>=4 for c in eligible),
                  train=[train[c] for c in reserved], rare=[c in eligible for c in reserved],
                  held_true=[[t[c] for t in held] for c in reserved])
    a = [row[:] for row in rows]
    scores = []
    for b in range(1000):
        if b:
            null(a,rng)
        chosen = fit(a,eligible)
        ev = evaluate(a,chosen)
        scores.append(ev['score'])
        if b == 0:
            result.update(ev, chosen=chosen, recovered=len(set(chosen)&set(reserved)))
    result.update(rank=sum(s>=scores[0] for s in scores), null_positive=sum(s>0 for s in scores[1:]))
    return result


if __name__ == '__main__':
    start = perf_counter()
    meta,data = generate()
    assert meta == json.loads((OUT/'plants.json').read_text())
    rates = [n for s in meta.values() for t in s['trials'] for n in t['counts']]
    assert min(rates)==1 and max(rates)>=12
    print([(len(a),len(b),c) for a,b,c in zip(FREE,MID,START)], T,H,flush=True)
    records = {}
    for j,(name,panels) in enumerate(data.items()):
        reserved = meta[name[:2]]['trials'][int(name[2:])]['reserved']
        records[name] = {arm:trial(rows,reserved,459000+3*j+k)
                         for k,(arm,rows) in enumerate(zip('DOA',panels))}
    for lang in meta:
        for arm in 'DOA':
            sample = [v[arm] for key,v in records.items() if key.startswith(lang)]
            print(lang,arm,sum(s['rank']<=50 for s in sample),min(s['rank'] for s in sample))
    (OUT/'screen.json').write_text(json.dumps(records))
    print(perf_counter()-start)
