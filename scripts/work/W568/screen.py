"""From repository root, python3 -B scripts/work/W568/screen.py"""
import hashlib
import json
import random
import sys
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, groupby
from pathlib import Path
from exact import brute, joint, replay

sys.path.insert(0,'scripts/work/W424')
from openings import from_json, verify_csv, NAMES, LENGTHS, JSON_CARRIER, CSV_CARRIER

OUT = Path('results/work/W568')
REG = Path('results/work/W424/registration.json')
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
SHORT = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
PAIRS = list(combinations(range(3),2))


def seed(arm,case):
    return random.Random(int.from_bytes(hashlib.sha256(f'W568|{arm}|{case}'.encode()).digest(),'big'))


def write(name,data):
    (OUT/(name+'.json')).write_text(json.dumps(data,indent=1)+'\n')


def legal(w):
    return all(x!=y for x,y in zip(w,w[1:]))


def select(depths):
    tri = list(combinations(range(9),3))
    strength = {g:min(depths[e] for e in combinations(g,2)) for g in tri}
    options = Counter({(a,b):strength[a]+strength[b] for a,b in combinations(tri,2)
                       if set(a).isdisjoint(b)})
    assert len(options)==840
    best = max(options.values())
    top = sorted(k for k,v in options.items() if v==best)
    return top[0], [strength[g] for g in top[0]], len(top)


def load():
    raw = verify_csv(from_json())
    rows = json.loads(JSON_CARRIER.read_text())['messages']
    for name,w in zip(NAMES,raw):
        digits = rows[name]['rows']
        check = []
        for a,b in zip(digits[::2],digits[1::2]):
            up = [25*x+5*y+z for x,y,z in zip(a[::3],a[1::3],b[::3])]
            down = [25*x+5*y+z for x,y,z in zip(b[2::3],b[1::3],a[2::3])]
            assert len(down) <= len(up) <= len(down)+1
            check.extend([v for pair in zip(up,down) for v in pair]+up[len(down):])
        assert check==w
    vals = sorted({x for w in raw for x in w[1:]})
    words = [[vals.index(x) for x in w[1:]] for w in raw]
    assert len(vals)==83 and tuple(map(len,words))==LENGTHS
    assert all(w[0]==66 and legal(w) for w in words)
    reg = json.loads(REG.read_text())
    assert reg['panel_order']==NAMES and tuple(reg['body_lengths'])==LENGTHS
    depths = {(a,b):d for a,b,d in reg['pair_depths']}
    assert depths=={(a,b):next(i for i,(x,y) in enumerate(zip(words[a],words[b])) if x!=y)
                    for a,b in combinations(range(9),2)}
    groups,strength,ties = select(depths)
    atlas = json.loads(ATLAS.read_text())
    masks = [set() for _ in words]
    assert len(atlas['rows'])==18
    for row in atlas['rows']:
        assert len(row['bodies'])==len(row['coordinates'])==2
        for name,(s,e) in zip(row['bodies'],row['coordinates']):
            i = SHORT.index(name)
            assert 24<=s<e<=len(words[i])
            names = {}
            assert [names.setdefault(x,len(names)) for x in words[i][s:e]]==row['core_signature']
            masks[i].update(range(s,e))
    assert {k:len(m) for k,m in zip(SHORT,masks)}==atlas['overlap']['unique_endpoint_coverage']
    free = [sorted(set(range(24,len(w)))-m) for w,m in zip(words,masks)]
    clocks = [sorted(set.intersection(*(set(free[i]) for i in g))) for g in groups]
    runs = [[len(list(it)) for _,it in groupby(enumerate(ts),lambda z:z[1]-z[0])] for ts in clocks]
    info = dict(groups=groups,strength=strength,optima=ties,clocks=clocks,runs=runs,
                free=list(map(len,free)),paths={str(p):hashlib.sha256(p.read_bytes()).hexdigest()
                                               for p in (REG,ATLAS,JSON_CARRIER,CSV_CARRIER)})
    return words,groups,free,clocks,info


def plant(words,groups,free,clocks,positive,case):
    locations = seed('locations',case)
    rng = seed('fill',case)
    w = [a.copy() for a in words]
    for a,idx in zip(w,free):
        for i in idx:
            a[i] = None
    for g,ts in zip(groups,clocks):
        six = ts
        if len(ts)>6:
            while True:
                six = sorted(locations.sample(ts,6))
                if all(b-a>1 for a,b in zip(six,six[1:])):
                    break
        for t in ts:
            pattern = [0,1,2]
            if positive and t in (six[0],six[-1]):
                pattern = [0,0,0]
            elif not positive and t in six:
                i,j = PAIRS[six.index(t)%3]
                pattern[j] = i
            while True:
                ranks = rng.sample(range(83),3)
                if all(ranks[k] not in w[i][t-1:t+2] for i,k in zip(g,pattern)):
                    break
            for i,k in zip(g,pattern):
                w[i][t] = ranks[k]
    for a,idx in zip(w,free):
        for t in idx:
            if a[t] is None:
                x = rng.randrange(83)
                while x in a[t-1:t+2]:
                    x = rng.randrange(83)
                a[t] = x
        assert legal(a) and a[0]==66
    return w


def shuffle(words,free,rng,attempts):
    packet = []
    for i,(a,idx) in enumerate(zip(words,free)):
        w = a.copy()
        bag = [a[t] for t in idx]
        while True:
            attempts[i] += 1
            rng.shuffle(bag)
            for t,x in zip(idx,bag):
                w[t] = x
            if legal(w):
                break
        packet.append(w)
    return packet


def score(w,groups,clocks):
    details = []
    p = t = 0
    for (a,b,c),ts in zip(groups,clocks):
        triples = []
        count = 0
        for u in ts:
            size = len({w[a][u],w[b][u],w[c][u]})
            count += (0,3,1,0)[size]
            if size==1:
                triples.append(u)
        pairs = [[u for u in ts if w[i][u]==w[j][u]] for i,j in combinations((a,b,c),2)]
        assert count==sum(map(len,pairs))
        assert all(sorted(set(x)&set(y))==triples for x,y in combinations(pairs,2))
        details.append(dict(P=count,T=len(triples),pairs=pairs,triples=triples))
        p += count
        t += len(triples)
    return p,t,details


def tails(dist,p,t):
    d = {u:n for (r,u),n in dist.items() if r==p}
    denom = sum(d.values())
    return Fraction(sum(n for u,n in d.items() if u>=t),denom), max(d)


def test(w,groups,free,clocks,dist,arm,case,n):
    p,t,details = score(w,groups,clocks)
    exact,ceiling = tails(dist,p,t)
    hist = Counter()
    attempts = [0]*9
    rng = seed(arm,case)
    for _ in range(n):
        sim = shuffle(w,free,rng,attempts)
        r,u,_ = score(sim,groups,clocks)
        hist[r,u] += 1
    mc = Fraction(1+sum(v for (r,u),v in hist.items() if u>=t),n+1)
    lo,hi = sorted([exact,mc])
    call = 2*lo<=Fraction(1,20) and hi<=Fraction(1,20) and all(z['T'] for z in details)
    return dict(P=p,T=t,details=details,ceiling=ceiling,exact=str(exact),conditional=float(exact),
                N=float(mc),holm_sorted=[min(1,float(2*lo)),min(1,float(max(2*lo,hi)))],
                call=call,attempts=attempts,hist=[[r,u,v] for (r,u),v in sorted(hist.items())])


def main():
    start = time.perf_counter()
    checks = brute()
    words,groups,free,clocks,info = load()
    print(info,flush=True)
    runs = sum(info['runs'],[])
    dist = joint(83,runs)
    assert replay(83,runs)==dist
    write('law',dict(info=info,brute=checks,counts=[[p,t,n] for (p,t),n in sorted(dist.items())]))
    calls = []
    for pos,arm in [(True,'positive'),(False,'negative')]:
        results = []
        for case in range(24):
            w = plant(words,groups,free,clocks,pos,case)
            row = test(w,groups,free,clocks,dist,arm,case,199)
            assert all((d['P'],d['T'])==(6,4*pos//2) for d in row['details'])
            results.append(row)
        calls.append(sum(r['call'] for r in results))
        write(arm,results)
        print(arm,calls[-1],flush=True)
    assert calls[0]>=18 and calls[1]<=2
    eye = test(words,groups,free,clocks,dist,'eye',0,999)
    eye['seconds'] = time.perf_counter()-start
    print(eye)
    write('eye',eye)


if __name__=='__main__':
    main()
