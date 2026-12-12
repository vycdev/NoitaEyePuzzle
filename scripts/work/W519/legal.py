"""Supplied synthetic packets with legal rank inventory, no Eye read."""
from random import Random
from collections import Counter
import json
from time import perf_counter
from hashlib import sha256
from trial import MENU, OUT, SIZES, encode, decode, book, ABC, shuffled
from replay import positions


def packet(lang,a):
    rng = Random(int(sha256(f'W519|Legal-{lang}-{a}|0'.encode()).hexdigest(),16))
    s = book(lang)
    starts = [rng.randrange(len(s)-n+1) for n in SIZES]
    rows = [s[j:j+n] for j,n in zip(starts,SIZES)]
    c = [encode(row,a) for row in rows]
    hist = Counter(x for y in c for x in y)
    def replace(y,i,x):
        hist[y[i]] -= 1
        hist[x] += 1
        y[i] = x
    repeats = 0
    for y in c:
        prev = 66
        for i,v in enumerate(y):
            if v==prev:
                bad = {prev,*y[i+1:i+2]}
                ok = [x for x in range(83) if x not in bad]
                replace(y,i,rng.choice([x for x in ok if not hist[x]] or ok))
                repeats += 1
            prev = y[i]
    missing = [v for v in range(83) if not hist[v]]
    for x in missing:
        row,i = rng.choice([(y,i) for y in c for i,v in enumerate(y)
                           if hist[v]>1 and (x!=66 or i>0)])
        replace(row,i,x)
    assert all(hist[v]>0 for v in range(83)) and len({x for y in c for x in y})==83
    assert all(u!=v for y in c for u,v in zip([66]+y,y))
    loss = sum(x!=v for y,p in zip(c,rows) for x,v in zip(decode(y,a),p))
    return c,dict(changes=loss,repeats=repeats,missing=len(missing),starts=starts)


def scores(rows,check):
    both = [[],[]]
    for a in MENU:
        h = f = 0
        for row in rows:
            i = j = 0
            for addr,t in positions(len(row),a):
                x = (row[addr]-t)%83
                i = i+1 if x<30 else 0
                j = j+1 if x<30 or x>=68 else 0
                if i>h:
                    h = i
                if j>f:
                    f = j
        if check:
            import re
            lines = []
            for row in rows:
                p = decode(row,a)
                assert encode(p,a)==row
                lines.append(''.join(ABC[x] for x in p))
            assert [h,f]==[max(len(s) for l in lines for s in re.findall(pattern,l))
                            for pattern in ['[A-ZÅÄÖ ]+','[A-Za-zÅÄÖ ]+']]
        both[0].append(h)
        both[1].append(f)
    return both


def main():
    before = perf_counter()
    out = {}
    for lang in ['EN','FI']:
        for a in MENU:
            c,info = packet(lang,a)
            obs = scores(c,True)
            hits = [0,0]
            maxnull = [0,0]
            for i in range(199):
                d = shuffled(c,66,i,f'LegalN-{lang}-{a}')
                for j,q in enumerate(scores(d,i==0)):
                    hits[j] += max(q)>=max(obs[j])
                    maxnull[j] = max(maxnull[j],max(q))
            result = [q.index(max(q))==MENU.index(a) and q.count(max(q))==1 and h<10
                      for q,h in zip(obs,hits)]
            print(lang,a,info['changes'],list(map(max,obs)),hits,result,flush=True)
            out[lang+'-'+a] = dict(info,scores=obs,hits=hits,maxnull=maxnull,passed=result)
    out['seconds'] = perf_counter()-before
    print(out['seconds'])
    (OUT/'legal.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
