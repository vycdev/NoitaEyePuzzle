"""Audit support, source streams and decisions by different calculations."""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools
import json
import math
from time import perf_counter
import numpy as np
from shared import B, F, OUT, rng, book
from practice import Source


def supports(lang):
    cnt,_,alpha = book(lang)
    sizes = defaultdict(list)
    for w in sorted(cnt):
        sizes[len(w)].append(w)
    @lru_cache(None)
    def summed(n,must_match):
        groups = defaultdict(list)
        for w in sizes[n]:
            groups[''.join(w[i] for i in must_match)].append(cnt[w])
        return sum(sum(g)**2 for g in groups.values()),sum(len(g)**2 for g in groups.values())

    def mass(i,n,changes,ends):
        same = {r for r in range(n) if i+r not in changes}
        delta = [r for r in range(n) if i+r in ends]
        s = t = 0
        for k in range(len(delta)+1):
            for subset in itertools.combinations(delta,k):
                a,b = summed(n,tuple(sorted(same.union(subset))))
                s+=(-1)**k*a
                t+=(-1)**k*b
        return s,t

    ref = json.loads((OUT/'support.json').read_text())[lang]
    sample = json.loads((OUT/('word_'+lang+'.json')).read_text())['usage']
    s = Source(lang,'word')
    tests=0
    res = {}
    for plan,data in zip(s.windows,ref):
        z = plan.end+1
        starts = Counter({17:1})
        counts = Counter({17:1})
        changes = {j for a,k in plan.edits for j in range(a,a+k)}
        ends = {j for a,k in plan.edits for j in (a,a+k-1)}
        legal = {}
        for j in range(19,z+1):
            for n in sizes:
                i=j-n-1
                if i<17 or j-1 in ends:
                    continue
                total,num = mass(i,n,changes,ends)
                if total:
                    starts[j] += starts[i]*total
                    counts[j] += counts[i]*num
                    legal[i,j] = total,num
        assert data['mass']==starts[z] and data['paths']==counts[z]
        for i in range(17,z):
            tab = {j:(t.mass,len(t.a)) for j,t in plan.edges[i]}
            for j in range(i+2,z+1):
                assert tab.get(j) == (legal.get((i,j)) if plan.suffix[j] else None)
                tests+=1
        for c,k in plan.edits:
            # Remove transitions straddling this entire edit, leaving only split paths.
            split = Counter({17:1})
            for j in range(19,z+1):
                for i in range(17,j-1):
                    if i>c or j-1<c+k:
                        split[j] += split[i]*legal.get((i,j),(0,0))[0]
            assert split[z]/starts[z]==data['endpoints'][str(c+k-1)]['split']
            if k!=1:
                continue
            # All vocabulary pairs of each feasible length. Direct cell comparisons.
            joint = Counter()
            for n,words in sizes.items():
                a = np.array([list(map(alpha.index,w)) for w in words],np.int8)
                for i in range(max(17,c-n+1),c+1):
                    j=i+n+1
                    if not (starts[i] and plan.suffix[j] and (i,j) in legal):
                        continue
                    ok = np.ones((len(a),len(a)),bool)
                    for d,ch in enumerate(a.T,i):
                        if d in ends:
                            ok &= ch[:,None]!=ch
                        elif d not in changes:
                            ok &= ch[:,None]==ch
                    for u,v in zip(*np.where(ok)):
                        x,y = words[u],words[v]
                        joint[x,y]+=starts[i]*cnt[x]*cnt[y]*plan.suffix[j]
            check = data['endpoints'][str(c)]
            assert sum(joint.values())==starts[z] and len(joint)==check['pairs']
            assert math.isclose(starts[z]**2/sum(v*v for v in joint.values()),check['eff'])
            for x,y,p in check['top']:
                assert math.isclose(joint[x,y]/starts[z],p)
            p10 = sum(v for k,v in joint.most_common(10))/starts[z]
            assert math.isclose(p10,check['top10'])
        for c,k in plan.edits:
            rec = sample['by_edit_start'][str(c)]
            e = data['endpoints'][str(c+k-1)]
            n = rec['n']
            p,q = e['top10'],e['split']
            def standard(a,p):
                return (a-n*p)/math.sqrt(n*p*(1-p)) if 0<p<1 else None
            res[c] = dict(top10=p,sampled_top10=rec['top10']/n,
                          top10_z=standard(rec['top10'],p),split_z=standard(sample['split'][str(c)],q))
    return dict(transitions=tests,edits=res)


def independent_word(g,s):
    known = {}
    for a,b,w in zip((0,6),(1,8),s.windows):
        left,right = w.draw(g)
        for j,word in ((a,left),(b,right)):
            assert word[-1:]==s.space
            assert all(p+s.space in allowed for p in word[:-1].split(s.space))
            known[j]=dict(enumerate(s.space+word,16))
    for j in (2,7):
        known[j]={}
    rows = []
    for j,n in enumerate(B.LEN):
        for r in range(50):
            start = g.randrange(len(s.right)-n)
            row = [None]+list(s.right[start:start+n-1])
            for i in range(j):
                d = B.L.SPRE[i,j]
                row[1:d+1] = rows[i][1:d+1]
            for t,x in known.get(j,{}).items():
                row[t]=x
            if j==7 and row[21]==known[8][21]:
                continue
            if j==1 and row[50]==rows[0][50]:
                continue
            if all(row[d+1]!=rows[i][d+1] for i,d in ((i,B.L.SPRE[i,j]) for i in range(j))):
                rows.append(row)
                break
        else:
            raise RuntimeError('panel cap')
    return [bytes(r[1:]) for r in rows]


def audit_sources(lang):
    global allowed
    sw,ss = Source(lang,'word'),Source(lang,'span')
    allowed = set(sw.lex.words)
    F['BOOKS'] = {lang:ss.right}
    for s in (sw,ss):
        g,h = [rng('replay',lang,s.arm) for _ in range(2)]
        stats = [0,0]
        for i in range(1000):
            if s==sw:
                ref = independent_word(h,s)
            else:
                ref = F['source'](h,lang,stats)
                for j in (0,1,2,6,7,8):
                    ref[j] = ref[j][:15]+s.space+ref[j][16:]
            assert ref == s.packet(g) and h.getstate()==g.getstate()
        assert s==sw or stats==s.stats
    return dict(word=sw.stats,span=ss.stats,n=1000)


def trace(pack,deck,kind):
    rows = []
    for glyphs in pack:
        row = [-1]
        d = deck.copy()
        for v in glyphs[1:]:
            if kind=='SD':
                prev = glyphs[len(row)-1] if len(row)>1 else deck[0]
                r = [a for a in deck if a!=prev].index(v)
            else:
                i = d.index(v)
                assert i
                r = i-1
                d[0],d[i]=d[i],d[0]
                if kind=='U1':
                    d = d[:1]+d[i+1:]+d[1:i+1]
            row.append(r)
        rows.append(row)
    return rows


def eyes():
    mask = set()
    for i,j in itertools.combinations(range(9),2):
        for k in range(1,min(B.LEN[i],B.LEN[j])):
            if B.E[i][1:k+1]==B.E[j][1:k+1]:
                continue
            if (i,j)==(0,1) and 25<=k<=55 or i>=6 and 21<=k<=42:
                continue
            mask.add((i,j,k))
    assert mask==B.OTHER
    out = []
    for name in B.READ:
        dn,kind = name.split('.')
        y = trace(B.E,B.DK[dn],kind)
        assert np.array_equal(B.C['grid']([y])[0],B.C['ref_trace'](B.E,B.SPEC[name]))
        outside = {(i,j,k) for i,j,k in mask if y[i][k]==y[j][k]}
        edits = {(i,j,k) for i,j,c,w in B.EDITS for k in range(c,c+w)}
        assert all(y[i][k]!=y[j][k] for i,j,k in edits)
        r = sum((i,j,k+1) in outside for i,j,k in outside)
        m = sum(y[i][k]!=y[j][k] for i,j,start,last in [(0,1,25,49),(6,8,21,42)]
                for k in range(start,last+1) if (i,j,k) not in edits)
        out.append([m,r,len(outside)])
    return out


def decisions():
    target = json.loads((OUT/'eyes.json').read_text())
    x = eyes()
    assert x==target['eye']
    checks = Counter()
    for arm,lang in itertools.product(('word','span'),B.LANG):
        obj = json.loads((OUT/f'{arm}_{lang}.json').read_text())
        for m,row in obj['cells'].items():
            data = target['cells'][arm+lang+m]
            @lru_cache(None)
            def value(a,b):
                tr = row['hist']['train']
                return sum(n for i,j,n in tr if i<=a)*sum(n for i,j,n in tr if j<=b)
            ca = [(value(a,b),n) for a,b,n in row['hist']['cal']]
            @lru_cache(None)
            def num(a,b):
                v = value(a,b)
                return 1+sum(n for score,n in ca if score<=v) if a>=0 else -1
            own = sum(n for a,b,n in row['hist']['own'] if num(a,b)<=100)
            assert [own]*6==row['controls']['own']['flags']
            for name,packs in obj['alt'].items():
                p = [[num(a,b) for a,b,k in packet] for packet in packs]
                checks[name]+=len(p)*6
                valid = [sum(a>=0 for a in col) for col in zip(*p)]
                flags = [sum(0<a<=100 for a in col) for col in zip(*p)]
                assert flags==row['controls'][name]['flags'] and valid==row['controls'][name]['valid']
                if name in ('labels','decks'):
                    assert p==row['controls'][name]['p_num']
            for j,(a,b,k) in enumerate(x):
                checks['eye']+=1
                assert num(a,b)==data['numerator'][j]
                assert (num(a,b)<=100 and own<=10 and row['controls']['nc']['flags'][j]>=400)==data['passed'][j]
    return checks


if __name__=='__main__':
    t = perf_counter()
    result = dict(decisions=decisions())
    for lang in B.LANG:
        result[lang] = dict(independent=supports(lang),streams=audit_sources(lang))
        print(lang,result[lang],flush=True)
    result['seconds'] = perf_counter()-t
    print(result['decisions'],result['seconds'])
    B.dump('replay',result)
