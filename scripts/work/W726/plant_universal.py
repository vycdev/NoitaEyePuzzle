"""Fresh supplied-order qualification for the universal certificates."""
from collections import Counter
import json
import random
import re
import string
import time
import unicodedata
from inputs726 import w, dump, atlas, checked, start, forward
from trim import TIES,repair,union
from closure import Trace
from check726 import Replay
from universal import TAIL, tokens, backwards, comparisons, other_rows, equations, exact,dense
from omissions import choices,propose
from cover import cover
from deletion import check
from dual import split


def plant(rng,book,alphabet,rule,d,pairs,mode,lengths,openings):
    z = start(rule)
    head = [x for x in range(83) if x not in TAIL]
    while True:
        rng.shuffle(head)
        if z!=1 or head[0]!=66:
            break
    dd = head+TAIL
    frames = [[n,66,5][:z] for n in TAIL]
    pt = []
    for n in lengths:
        a = rng.randrange(len(book)-n)
        pt.append([alphabet.index(x) for x in book[a:a+n-z]])
    prefix = [((a,t),(b,t)) for a,b,n in openings for t in range(z,n+1)]
    for g in w.classes(list(pairs)+prefix):
        p,c = g[0]
        for q,u in g:
            pt[q][u-z] = pt[p][c-z]
    assert all(pt[a][u-z]==pt[b][v-z] for (a,u),(b,v) in pairs)
    key = [rng.randrange(82) for _ in range(max(lengths) if mode=='T' else 1)]
    table = {}
    def row(pre):
        h = tuple(pre[-d:])
        if h not in table:
            table[h] = rng.sample(range(82),len(alphabet))
        return table[h]
    if z==1:
        for t,y in enumerate(checked(dd,rule,[[dd[74],66,5]])[0]):
            rr = row(pt[0][:t])
            v = (y-key[t%len(key)])%82
            x = pt[0][t]
            if v in rr:
                rr[rr.index(v)] = rr[x]
            rr[x] = v
    y = [[(row(s[:t])[x]+key[t%len(key)])%82 for t,x in enumerate(s)] for s in pt]
    assert all(len(rr)==len(set(rr)) for rr in table.values())
    assert any(len({(v-u)%82 for u,v in zip(rr,rr[1:])})>1 for rr in table.values())
    m = forward(dd,rule,y,frames)
    assert all(a[1:3]==[66,5] for a in m)
    assert checked(dd,rule,m)==y
    for i,rr in enumerate(y):
        decoded = []
        for t,a in enumerate(rr):
            decoded.append(row(decoded).index((a-key[t%len(key)])%82))
        assert decoded==pt[i]
    tr = Trace(y,z)
    assert not tr.solve(tr.bind(pairs),d,mode)[0]
    assert not Replay(y,z).solve(pairs,d,mode)[0]
    k = {c:key[(c-z)%len(key)] for c in range(z,max(lengths))}
    return dd,m,y,k


def certify(dd,m,y,k,rule,d,pairs,mode,rng,counts):
    z = start(rule)
    if rule[0]=='M':
        pos = dd.copy()
        for x in ([66,5] if z==1 else [5]):
            u = pos.index(x)
            pos[u],pos[0] = pos[0],x
        assert pos[0]==5 and pos[74:]==TAIL
        ids = tokens(m)
        assert ids==backwards(m)
        rotate = rule[1].endswith('U1')
        for (i,c),x in ids.items():
            if c>=4:
                delta = pos.index(ids[i,c-1]) if rotate else 0
                assert (pos.index(x)-delta-1)%82==y[i][c-z]
                counts['slot_replay'] += 1
        eq = list(equations(comparisons(pairs,d),ids,mode,rotate,True))
        for r in eq:
            lhs = sum(wt*(pos.index(j) if j<83 else k[j-83]) for j,wt in r.items() if j>=0)
            assert (lhs-r.get(-1,0))%82==0
        assert exact(eq)==dense(pairs,d,ids,mode,rotate,True)=='-'
        counts['M'] += 1
    else:
        pos = {v:i for i,v in enumerate(dd)}
        for i,s in enumerate(m):
            for c in range(3,len(s)):
                r = 0
                for h,wt in split(m,(i,c)).items():
                    if h=='c':
                        r += wt
                    elif h[0]=='x':
                        r += wt*pos[h[1]]
                    elif h[0]=='b':
                        r += wt*(pos[h[1]]<pos[h[2]])
                    else:
                        r += wt*k[h[1]]
                assert r==y[i][c-z]-k[c]
                counts['SD_replay'] += 1
        assert check(m,pairs,d,mode)[0]=='-'
        counts['SD'] += 1
        rows = list(other_rows(pairs,d))
        sample = next(choices(m,rows,Counter(rows),rng))
        try:
            assert propose(m,pairs,sample,d,time.monotonic()+90) is None
            counts['SD_restricted'] += 1
        except TimeoutError:
            counts['SD_restricted_timeout'] += 1
        if d in (5,14):
            try:
                result = cover(m,pairs,d)
                assert 'proofs' not in result
                counts['SD_full_'+result.get('status','size_cap')] += 1
            except TimeoutError:
                counts['SD_full_timeout'] += 1


def main():
    t0 = time.monotonic()
    rng = random.Random(726)
    panels = json.load(open(w.MSG_PATH))['messages']
    lengths = [len(panels[a]['values']) for a in w.NAMES]
    openings = json.loads(TIES.read_text())['opening_pairs']
    tab = atlas()
    fix = repair(tab)
    counts = Counter()
    for lang,book,suffix in [('EN',w.KAL_EN,''),('FI',w.KAL_FI,'ÅÄÖ')]:
        alphabet = string.ascii_uppercase+suffix
        text = unicodedata.normalize('NFC',open(book,encoding='utf8').read()).upper()
        text = re.sub('[^'+alphabet+']+',' ',text).strip()
        for layout,pairs,depths in [('H',sorted(union(tab)),[4,14]),('repair',sorted(union(fix)),[4,5])]:
            for d in depths:
                for mode in 'CT':
                    for rule in w.YRULES:
                        args = plant(rng,text,alphabet+' ',rule,d,pairs,mode,lengths,openings)
                        certify(*args,rule,d,pairs,mode,rng,counts)
                print(lang,layout,d,counts,round(time.monotonic()-t0,2),flush=True)
    dump('plant_universal.json',dict(counts=counts,seconds=round(time.monotonic()-t0,3)))


if __name__=='__main__':
    main()
