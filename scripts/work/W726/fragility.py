"""Follow-up 15: sensitivity to a single substitution in a copy template."""
from collections import defaultdict
import csv
from itertools import combinations
import random
import re
import string
import time
import unicodedata
import sys
from inputs726 import w, OUT, dump, atlas, checked, start, forward, decks
from trim import repair,union,TIES
from closure import Trace,Clock
from check726 import Replay,Partition
import json


def schedules():
    tab = atlas()
    yield 'H',sorted(union(tab))
    yield 'repair',sorted(union(repair(tab)))


def sensitivity(pairs):
    # Widest path in an unaffected clock graph. Edge capacity counts how
    # many preceding pairs can be compared without touching the error.
    groups = w.classes(pairs)
    tags = {a:n for n,g in enumerate(groups) for a in g}
    links = []
    for g in groups:
        for a,b in combinations(g,2):
            (i,c),(j,t) = a,b
            d = 0
            while d<43 and tags.get((i,c-1-d),-1)==tags.get((j,t-1-d),-2):
                d += 1
            links.append((a,b,d))
    result = {}
    for e in sorted(tags):
        pivot,loc = e
        tests = []
        edges = []
        for (i,c),(j,t),maxd in links:
            r = maxd
            if pivot==i and loc<c:
                r = min(r,c-loc-1)
            if pivot==j and loc<t:
                r = min(r,t-loc-1)
            if e in ((i,c),(j,t)):
                tests.append((r,c,t))
            else:
                edges.append((r,c,t))
        best = -1
        clk = Clock(137,'T',82)
        todo = sorted(edges)
        for d in range(max(t[0] for t in tests),-1,-1):
            while todo and todo[-1][0]>=d:
                _,u,v = todo.pop()
                clk.add(u,v,0)
            if any(r>=d and clk.find(c)[0]==clk.find(t)[0] for r,c,t in tests):
                best = d
                break
        result[e] = {'C':max(r for r,c,t in tests),'T':best}
    return result


def direct(pairs,e,d,mode):
    # Rebuild history buckets with a unique marker for the damaged site.
    sites = {x for p in pairs for x in p}
    s = Partition(sites)
    for a,b in pairs:
        s.combine(a,b)
    label = s.labels()
    original = label[e]
    label[e] = None
    data = defaultdict(set)
    target = None
    for a in sites:
        i,t = a
        h = tuple(label.get((i,u),(i,u)) for u in range(t-d,t))
        if a==e:
            target = h
        else:
            data[h,label[a]].add(t)
    others = data[target,original]
    if mode=='C' or not others:
        return bool(others)
    reached = {e[1]}
    while True:
        n = len(reached)
        for times in data.values():
            if not reached.isdisjoint(times):
                reached.update(times)
        if len(reached)==n:
            return not reached.isdisjoint(others)


def geometry():
    t0 = time.monotonic()
    out = []
    for layout,pairs in schedules():
        for e,ans in sensitivity(pairs).items():
            for mode,bound in ans.items():
                for d in {bound,bound+1,4}:
                    if 0<=d<=43:
                        assert direct(pairs,e,d,mode)==(d<=bound)
            out.append((layout,*e,ans['C'],ans['T']))
    with (OUT/'fragility.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('layout panel c lastC lastT'.split())
        wr.writerows(out)
    dump('fragility.json',{'seconds':round(time.monotonic()-t0,3)})


def plant(rng,book,alphabet,dd,rule,mode,pairs,sens,lengths,prefix,observe=None):
    z = start(rule)
    frames = [[n,66,5][:z] for n in dd[74:]]
    d = 4
    k = [rng.randrange(82) for _ in range(max(lengths) if mode=='T' else 1)]
    pt = []
    for n in lengths:
        i = rng.randrange(len(book)-n)
        pt.append([alphabet.index(c) for c in book[i:i+n-z]])
    for g in w.classes(list(pairs)+prefix[z]):
        p,t = g[0]
        for q,u in g:
            pt[q][u-z] = pt[p][t-z]
    assert all(pt[i][c-z]==pt[j][v-z] for (i,c),(j,v) in pairs)
    tables = {}
    def row(seq,t):
        history = tuple(seq[max(0,t-d):t])
        if history not in tables:
            tables[history] = rng.sample(range(82),len(alphabet))
        return tables[history]
    def value(seq,t):
        return (row(seq,t)[seq[t]]+k[t%len(k)])%82
    def audit(y,truth):
        wire = forward(dd,rule,y,frames)
        assert all(m[1:3]==[66,5] for m in wire)
        assert checked(dd,rule,wire)==y
        for obs,seq in zip(y,truth):
            decoded = []
            for t,rank in enumerate(obs):
                decoded.append(row(decoded,t).index((rank-k[t%len(k)])%82))
            assert decoded==seq
            assert obs==[value(seq,t) for t in range(len(seq))]
    if z==1:
        target = checked(dd,rule,[[dd[74],66,5]])[0]
        for t,y in enumerate(target):
            rr = row(pt[0],t)
            v = (y-k[t%len(k)])%82
            x = pt[0][t]
            if v in rr:
                rr[rr.index(v)] = rr[x]
            rr[x] = v
    y = [[value(seq,t) for t in range(len(seq))] for seq in pt]
    audit(y,pt)
    assert all(len(rr)==len(set(rr)) for rr in tables.values())
    assert any(len({(v-u)%82 for u,v in zip(rr,rr[1:])})>1 for rr in tables.values())
    def conflict(data):
        tr = Trace(data,z)
        r,i,v,_,ties,_ = tr.solve(tr.bind(pairs),d,mode)
        ref = Replay(data,z)
        bad,n,x,a = ref.solve(pairs,d,mode)
        assert bool(r)==bool(bad) and (i,v)==(n,x) and (r or ties==a)
        return bool(r),i>1
    assert not conflict(y)[0]
    tested = marked = flagged = replay = inverse = 0
    for index,(p,c) in enumerate(sorted(sens)):
        old = pt[p][c-z]
        new = (old+rng.randrange(1,len(alphabet)))%len(alphabet)
        pt[p][c-z] = new
        changed = list(y)
        changed[p] = list(y[p])
        for t in range(c-z,min(c-z+d+1,len(pt[p]))):
            changed[p][t] = value(pt[p],t)
        assert changed[p][c-z]!=y[p][c-z]
        if index%31==0 or index==len(sens)-1:
            audit(changed,pt)
            replay += 1
        hit,late = conflict(changed)
        if observe is not None:
            observe((p,c),hit,late)
        assert hit or sens[p,c][mode]<d
        tested += 1
        marked += sens[p,c][mode]>=d
        flagged += hit
        inverse += hit and late
        pt[p][c-z] = old
    return tested,marked,flagged,replay,inverse


def experiment(callback=None):
    t0 = time.monotonic()
    rng = random.Random(726)
    panels = json.load(open(w.MSG_PATH))['messages']
    lengths = [len(panels[a]['values']) for a in w.NAMES]
    openings = json.loads(TIES.read_text())['opening_pairs']
    prefix = {z:[((i,c),(j,c)) for i,j,n in openings for c in range(z,n+1)] for z in [1,3]}
    out = []
    for name,pairs in schedules():
        sens = sensitivity(pairs)
        for lang,file,chars in [('EN',w.KAL_EN,''),('FI',w.KAL_FI,'ÅÄÖ')]:
            alphabet = string.ascii_uppercase+chars
            book = unicodedata.normalize('NFC',open(file,encoding='utf8').read()).upper()
            book = re.sub('[^'+alphabet+']+',' ',book).strip()
            for title,dd in decks().items():
                for rule in w.YRULES:
                    for mode in 'CT':
                        hook = None if callback is None else lambda e,h,l: callback(name,mode,e,h,l)
                        v = plant(rng,book,alphabet+' ',dd,rule,mode,pairs,sens,lengths,prefix,hook)
                        out.append((name,lang,title,*rule,mode,*v))
                print(name,lang,title,round(time.monotonic()-t0,2),flush=True)
    if callback is not None:
        with (OUT/'substitutions.tsv').open() as f:
            saved = list(csv.reader(f,delimiter='\t'))[1:]
        assert saved == [list(map(str,r)) for r in out]
        return
    with (OUT/'substitutions.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('layout lang deck kind frame mode tested marked flagged replay inverse'.split())
        wr.writerows(out)
    dump('substitutions.json',{'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    {'geometry':geometry,'plants':experiment}[sys.argv[1]]()
