"""Exact exchange of a rare alias among sites of the same consonant."""
from collections import Counter
from itertools import combinations
from math import comb
from time import perf_counter
import json
from audit import ROOT, rebuild
from screen import L, MID


def distribution(weights,k):
    n = Counter(weights)
    assert set(n)<={0,1,2}
    d = Counter()
    for twos in range(min(k,n[2])+1):
        for ones in range(min(k-twos,n[1])+1):
            d[twos*2+ones] += comb(n[2],twos)*comb(n[1],ones)*comb(n[0],k-twos-ones)
    assert sum(d.values())==comb(len(weights),k)
    return +d


def verify():
    for zeros in range(5):
        for ones in range(5):
            for twos in range(5):
                w = [0]*zeros+[1]*ones+[2]*twos
                for k in range(len(w)+1):
                    assert distribution(w,k)==Counter(map(sum,combinations(w,k)))


def strata(rows, res, key, vowels, mid, raw):
    parent = {x:c.lower() for c,seq in key.items() for x in seq}
    hosts = {parent[x] for x in res}
    for x in res:
        sites = [(j,i) for j in range(6) for i in mid[j] if rows[j][i]==x]
        if raw and not sites:
            continue
        top = {}
        for d in (-1,1):
            hist = Counter(rows[j][i+d] for j,i in sites)
            top[d] = sorted(hist,key=lambda y:(-hist[y],y))[:2]
        for j in range(6,9):
            a = rows[j]
            weights,obs = [],[]
            for i in range(1,len(a)):
                if parent[a[i]]!=parent[x]:
                    continue
                near = [parent[a[k]] for k in (i-1,i+1) if k<len(a)]
                if parent[x] in near or (raw and hosts.intersection(near)):
                    continue
                weight = 0
                if i in mid[j]:
                    if raw:
                        weight = sum(a[i+d] in top[d] for d in (-1,1))
                    else:
                        weight = int(all(c in vowels for c in near))
                weights.append(weight)
                if a[i]==x:
                    obs.append(weight)
            if obs:
                yield weights,obs


if __name__ == '__main__':
    begin = perf_counter()
    verify()
    meta = json.loads((ROOT/'plants.json').read_text())
    packets = [(n,r,s) for n,a,r,s in rebuild(meta,L) if a=='D']
    result = {}
    for lang in meta:
        vowels = 'aeiou'+('yäö' if lang=='FI' else '')
        for raw in [False,True]:
            for mask,mid in [('mask',MID),('full',[range(1,n-1) for n in L])]:
                total = Counter({0:1})
                obs = count = varying = 0
                for name,rows,res in packets:
                    if not name.startswith(lang):
                        continue
                    key = meta[lang]['trials'][int(name[2:])]['keys'][0]
                    for w,seen in strata(rows,res,key,vowels,mid,raw):
                        obs += sum(seen)
                        count += len(seen)
                        d = distribution(w,len(seen))
                        varying += len(d)>1
                        nxt = Counter()
                        for i,c in total.items():
                            for h,n in d.items():
                                nxt[i+h] += c*n
                        total = nxt
                den = sum(total.values())
                mean = sum(i*n for i,n in total.items())/den
                p = sum(n for i,n in total.items() if i>=obs)/den
                k = lang+'_'+('raw' if raw else 'vowel')+'_'+mask
                result[k] = dict(signs=count,varying=varying,observed=obs,expected=mean,p=p)
                print(k,result[k])
    (ROOT/'host.json').write_text(json.dumps(result))
    print(perf_counter()-begin)
