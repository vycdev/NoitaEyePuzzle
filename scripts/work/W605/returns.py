"""Prefix-conditioned controls and independent score replay."""
from trial import (A, LENGTHS, MENU, OUT, books, eyes, decode, replay, shuffled, save)
from collections import Counter
import hashlib, json, random, re, time


def draw(packet, arm, r):
    rng = random.Random(int(hashlib.sha256(('W605|%s|%d'%(arm,r)).encode()).hexdigest(),16))
    k = 0 if arm=='N' else 23
    out = []
    for row in packet:
        while True:
            z = row.copy()
            for i in range(len(row)-1,k,-1):
                j = rng.randrange(k,i+1)
                z[i],z[j] = z[j],z[i]
            if z[0]!=66 and all(z[i]!=z[i-1] for i in range(1,len(z))):
                out.append(z)
                break
    assert out==shuffled(packet,r,arm,k)
    return out


def runs(x, path):
    basic = mixed = repeat = a = b = 0
    visited = {}
    triple = False
    for v,i in zip(x,path):
        if v<30:
            a += 1
            visited[i] = visited.get(i,0)+1
            triple |= visited[i]>=3
            if triple:
                repeat = max(repeat,a)
            basic = max(basic,a)
        else:
            visited.clear()
            triple = False
            a = 0
        if v<30 or A[v].islower():
            b += 1
            mixed = max(mixed,b)
        else:
            b = 0
    return [basic,mixed,repeat]


def check(x,path):
    words = ''.join(A[v] for v in x)
    peak = 0
    for match in re.finditer('[A-ZÅÄÖ ]+',words):
        if max(Counter(path[match.start():match.end()]).values())>=3:
            peak = max(peak,len(match.group()))
    return peak


def measure(packet,setting):
    result = []
    for y in packet:
        x,path = replay.inverse(setting,y)
        scores = runs(x,path)
        assert scores[2]==check(x,path)
        result.append(scores)
    return list(map(max,zip(*result)))


def main():
    start = time.perf_counter()
    assert runs([30]*3,[0]*3)==[0,0,0]
    assert runs([0]*3,[0]*3)==[3,3,3]
    assert runs([0,0,30,0],[0]*4)==[2,2,0]
    for lang,texts in books():
        for setting in MENU:
            sample = [replay.forward(setting,[A.index(c) for c in s[:n-1]]) for n,s in zip(LENGTHS,texts)]
            assert measure(sample,setting)==[135]*3
    receipt = json.loads((OUT/'receipt.json').read_text())
    packet = eyes()[2]
    base = [measure(packet,m) for m in MENU]
    assert [s[:2] for s in base]==receipt['scores']
    print(base,flush=True)
    records = {'eyes':base}
    for arm in ['N','P23']:
        best = {0:None,2:None}
        draws = []
        for r in range(1,200):
            p = draw(packet,arm,r)
            s = [measure(p,m) for m in MENU]
            if arm=='N':
                assert [v[:2] for v in s]==receipt['nulls'][r-1]
            draws.append(s)
            for k in best:
                for j,v in enumerate(s):
                    if best[k] is None or v[k]>best[k][0]:
                        best[k] = [v[k],r,j,[''.join(A[c] for c in decode(MENU[j],y)[0]) for y in p]]
        for k in best:
            obs = max(v[k] for v in base)
            print(arm,k,best[k][:3],sum(max(v[k] for v in s)>=obs for s in draws),flush=True)
        records[arm] = [draws,best]
    save('returns.json',records)
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
