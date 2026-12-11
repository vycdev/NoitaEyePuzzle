"""Fresh packet check with independent site-level scoring and subset DP."""
from collections import Counter
import json
from time import perf_counter
from plants import OUT, L, generate
from screen import MID
from host import distribution, strata
from audit import rebuild


def recurrence(w,k):
    dp = [Counter() for _ in range(k+1)]
    dp[0][0] = 1
    for value in w:
        for i in range(k-1,-1,-1):
            for score,n in dp[i].items():
                dp[i+1][score+value] += n
    assert dp[k]==distribution(w,k)
    return dp[k]


def independent(rows,res,key,vowels,mid,raw):
    lookup = {num:c.lower() for c,values in key.items() for num in values}
    targets = {lookup[c] for c in res}
    for x in res:
        host = lookup[x]
        sides = [[],[]]
        for j in range(6):
            for i in mid[j]:
                if rows[j][i]==x:
                    sides[0].append(rows[j][i-1])
                    sides[1].append(rows[j][i+1])
        if raw and not sides[0]:
            continue
        top = [set(y for y,n in Counter(sorted(xs)).most_common(2)) for xs in sides]
        for j in range(6,9):
            a = rows[j]
            weights,observed = [],[]
            for i,x0 in enumerate(a):
                if not i or lookup[x0]!=host:
                    continue
                near = set(lookup[v] for v in a[i-1:i+2:2])
                if near & (targets if raw else {host}):
                    continue
                value = 0
                if i in mid[j]:
                    value = ((a[i-1] in top[0])+(a[i+1] in top[1]) if raw else
                             int(near.issubset(vowels)))
                weights.append(value)
                if x0==x:
                    observed.append(value)
            if observed:
                yield host,weights,observed


def study(meta,packets):
    result = {}
    for lang in meta:
        vowels = set('aeiou'+('yäö' if lang=='FI' else ''))
        for raw in [True,False]:
            for mask,mid in [('mask',MID),('full',[range(1,n-1) for n in L])]:
                by = {c:[0,0.] for c in meta[lang]['stats']['top']}
                dist = [1]
                for name,rows,res in packets:
                    if not name.startswith(lang):
                        continue
                    key = meta[lang]['trials'][int(name[2:])]['keys'][0]
                    params = (rows,res,key,vowels,mid,raw)
                    parts = list(independent(*params))
                    assert [(w,s) for _,w,s in parts]==list(strata(*params))
                    for c,w,s in parts:
                        by[c][0] += sum(s)
                        by[c][1] += sum(w)*len(s)/len(w)
                        d = recurrence(w,len(s))
                        if d=={0:1}:
                            continue
                        nxt = [0]*(len(dist)+max(d))
                        for h,n in d.items():
                            for i,count in enumerate(dist):
                                nxt[i+h] += n*count
                        dist = nxt
                observed = sum(x[0] for x in by.values())
                p = sum(dist[observed:])/sum(dist)
                k = lang+'_'+('raw' if raw else 'vowel')+'_'+mask
                result[k] = dict(by=by,observed=observed,expected=sum(x[1] for x in by.values()),p=p)
                print(k,result[k],flush=True)
    return result


if __name__ == '__main__':
    begin = perf_counter()
    meta = json.loads((OUT/'plants.json').read_text())
    old = study(meta,[(n,r,s) for n,a,r,s in rebuild(meta,L) if a=='D'])
    ref = json.loads((OUT/'host.json').read_text())
    for k,item in old.items():
        assert ref[k]['p']==item['p'] and ref[k]['observed']==item['observed']
    meta,packets = generate(45909,192)
    fresh = study(meta,[(n,rows[0],meta[n[:2]]['trials'][int(n[2:])]['reserved'])
                        for n,rows in packets.items()])
    caps = {lang:[j for j,t in enumerate(s['trials']) if 'keys' not in t]
            for lang,s in meta.items()}
    (OUT/'replicate.json').write_text(json.dumps(dict(old=old,fresh=fresh,caps=caps)))
    print(caps,perf_counter()-begin)
