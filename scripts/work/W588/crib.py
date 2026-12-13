"""Run python3 -B scripts/work/W588/crib.py from root."""
import sys
import json
from hashlib import sha256
from random import Random
from itertools import groupby, product
from time import perf_counter
from pathlib import Path
from collections import Counter

sys.path.insert(0, 'scripts/work/W117')
from screen import PANELS, read_eyes

OUT = Path('results/work/W588')
WORDS = ['IM NOT SURE WHY THE GAME HAS SO MANY EYES'.split(),
         'YOU SHOULD SEE EYES APPEAR WHEN YOU ENTER A CODE CORRECTLY'.split()]
SIZES = (97,101,116,100,135,122,117,118,112)
PAIRS = [(i,i^1) for i in range(8)]
JOINS = [(i,i+1) for i in range(8)]


def seed(arm, r):
    return Random(int.from_bytes(sha256(f'W588|{arm}|{r}'.encode()).digest(),'big'))


def legal(x):
    return x[0]!=66 and all(a!=b for a,b in zip(x,x[1:]))


def data():
    x,y,h = read_eyes()
    chart = sorted(set().union(*x.values()))
    assert x==y and len(chart)==83 and chart[66]==66
    assert all(v[0]==66 for v in x.values())
    rows = [bytes(chart.index(g) for g in x[p][1:]) for p in PANELS]
    assert tuple(map(len,rows))==SIZES and all(map(legal,rows))
    return rows,h


def n1(rows,r):
    rng = seed('N1',r)
    out = []
    for row in rows:
        a = list(row)
        while True:
            rng.shuffle(a)
            if legal(a):
                assert sorted(a)==sorted(row)
                out.append(bytes(a))
                break
    return out


def words(r):
    rng = seed('words',r)
    out = []
    for w in WORDS:
        v = w.copy()
        v.remove('EYES')
        rng.shuffle(v)
        v.insert(w.index('EYES'),'EYES')
        out.append(v)
    return out


def tokens(w,contract):
    raw = ''.join('#' if contract and x=='EYES' else x for x in w)
    return ''.join(k.lower() if i%2 else k for k,g in groupby(raw) for i,_ in enumerate(g))


def code(x):
    d = {}
    return bytes(d.setdefault(k,len(d)) for k in x)


def matches(rows,t):
    # First-occurrence code mismatch is final at the first differing entry.
    target = code(t)
    out = [[] for _ in rows]
    for i,x in enumerate(rows):
        for s in range(len(x)-len(t)+1):
            d = {}
            for j,k in enumerate(target):
                if d.setdefault(x[s+j],len(d))!=k:
                    break
            else:
                out[i].append(s)
    return out


def scan(rows,a,b):
    ma,mb = matches(rows,a), matches(rows,b)
    hits = [[(i,s) for i,m in enumerate(mm) for s in m] for mm in (ma,mb)]
    key = code(a+b)
    for pairs in (PAIRS,JOINS):
        found = []
        for i,j in pairs:
            for s,t in product(ma[i],mb[j]):
                if pairs is JOINS and (s+len(a)!=len(rows[i]) or t):
                    continue
                if code(rows[i][s:s+len(a)]+rows[j][t:t+len(b)])==key:
                    found.append((i,s,j,t))
        hits.append(found)
    return hits


def same(x,y):
    return len(x)==len(y) and all((x[i]==x[j])==(y[i]==y[j])
                                   for i in range(len(x)) for j in range(i))


def replay(rows,a,b):
    mm = [[(i,s) for i,x in enumerate(rows) for s in range(len(x)-len(q)+1)
           if same(q,x[s:s+len(q)])] for q in (a,b)]
    joint = []
    for (i,s),(j,t) in product(*mm):
        if i!=j and PANELS[i][1]==PANELS[j][1]:
            if all((c==d)==(rows[i][s+k]==rows[j][t+l])
                   for k,c in enumerate(a) for l,d in enumerate(b)):
                joint.append((i,s,j,t))
    joins = []
    for j in range(1,len(rows)):
        n = len(rows[j-1])
        if same(a+b,(rows[j-1]+rows[j])[n-len(a):n+len(b)]):
            joins.append((j-1,n-len(a),j,0))
    return mm+[joint,joins]


def shared(rows,a,b):
    # The unshuffled occurrences in both quotes are unflagged.
    word = '#' if '#' in a else 'EYES'
    u,v = a.index(word), b.index(word)
    n = len(word)
    assert a.endswith(word) and v==len('YOUSHOULDSEE')
    def blocks(x,q,k):
        return [x[i+k:i+k+n] for i in range(len(x)-len(q)+1)]
    counts = []
    for pairs in (PAIRS,JOINS):
        total = equal = clean = 0
        for i,j in pairs:
            aa,bb = blocks(rows[i],a,u),blocks(rows[j],b,v)
            if pairs is JOINS:
                aa,bb = aa[-1:],bb[:1]
            total += len(aa)*len(bb)
            c,d = Counter(aa), Counter(bb)
            equal += sum(c[x]*d[x] for x in c)
            clean += sum(c[x]*d[x] for x in c if code(x)==code(word))
            # Direct constraints on eight (or two) positions.
        direct = 0
        for i,j in pairs:
            ss,tt = range(len(rows[i])-len(a)+1),range(len(rows[j])-len(b)+1)
            for s,t in (product(ss,tt) if pairs is PAIRS else [(ss[-1],0)]):
                if rows[i][s+u]==rows[j][t+v]:
                    direct += same(word*2,rows[i][s+u:s+u+n]+rows[j][t+v:t+v+n])
        assert direct==clean
        counts.append(dict(total=total,aligned=equal,word_partition=clean))
    return counts


def controls():
    checked = Counter()
    for c in range(2):
        a,b = [tokens(w,c) for w in WORDS]
        for mode in range(4):
            for r in range(24):
                rng = seed('plant',96*c+24*mode+r)
                rows = [bytearray((k+i)%2+81 for k in range(n)) for i,n in enumerate(SIZES)]
                i,j = (JOINS if mode==3 else PAIRS)[r%8]
                if mode<2:
                    i = r%9
                def pos(i,q):
                    return [0,SIZES[i]-len(q),rng.randrange(SIZES[i]-len(q)+1)][r//8]
                placements = [(i,pos(i,a),a),(j,pos(j,b),b)]
                if mode<2:
                    q = [a,b][mode]
                    placements = [(i,pos(i,q),q)]
                if mode==3:
                    placements = [(i,SIZES[i]-len(a),a),(j,0,b)]
                symbols = sorted(set(a+b))
                table = dict(zip(symbols,rng.sample(range(65),len(symbols))))
                for p,s,q in placements:
                    rows[p][s:s+len(q)] = bytes(table[t] for t in q)
                coord = tuple(v for p,s,q in placements for v in (p,s))
                for bad in range(2):
                    if bad:
                        p,s,q = placements[-1]
                        if mode>=2:
                            # Preserve both local bindings and break just the shared word token.
                            tok = '#' if c else 'E'
                            for h,t in enumerate(q):
                                if t==tok:
                                    rows[p][s+h]=70
                            assert same(q,rows[p][s:s+len(q)])
                        else:
                            rows[p][s+next(h for h,t in enumerate(q) if q.count(t)>1)]=70
                    assert all(map(legal,rows))
                    got = scan(rows,a,b)
                    assert got==replay(rows,a,b)
                    assert (coord in got[mode])==bool(1-bad)
                    checked[f'{c}/{mode}/{bad}']+=1
    return checked


def menu(rows,ws):
    return [len(h) for c in range(2) for h in scan(rows,*(tokens(w,c) for w in ws))]


def main():
    start = perf_counter()
    res = dict(controls=controls())
    rows,res['input'] = data()
    res['details'] = []
    for c in range(2):
        a,b = [tokens(w,c) for w in WORDS]
        got = scan(rows,a,b)
        assert replay(rows,a,b)==got
        res['details'].append(dict(tokens=[a,b],hits=got,shared=shared(rows,a,b),
                                   singles=[sum(n-len(q)+1 for n in SIZES) for q in (a,b)]))
    obs = menu(rows,WORDS)
    res['counts'] = obs
    for name in ['N1','words']:
        dist = Counter()
        for r in range(999):
            counts = menu(n1(rows,r),WORDS) if name=='N1' else menu(rows,words(r))
            dist[tuple(counts)] += 1
        res[name] = dict(hist=[[k,v] for k,v in sorted(dist.items())],
                         upper=(1+sum(v for k,v in dist.items() if sum(k)>=sum(obs)))/1000)
    res['seconds'] = perf_counter()-start
    print(json.dumps(res))
    (OUT/'screen.json').write_text(json.dumps(res,indent=2)+'\n')


if __name__=='__main__':
    main()
