"""Cross-check word draws and summaries by independent, direct constructions."""
from collections import Counter
import json
from itertools import product, permutations
from math import comb
from random import Random
from scipy.stats import binomtest

from local825 import TMP, OUT
from data815 import L, CORE, CELLS, model, base
from packets import SEED, Case, Pool, ARMS, book, WINDOW
from eyes import pattern, links
from screen import score, save, FIELDS
from run import Timer


def rng(*args):
    return Random('/'.join(map(str,(799,)+args)))


def tiny():
    class Pick:
        def __init__(self,k):
            self.k = k
        def randrange(self,n):
            assert 0<=self.k<n
            return self.k
    n = 0
    for wt in product(range(1,4),repeat=4):
        pool = Pool(range(4),wt)
        for k in range(4):
            for gone in permutations(range(4),k):
                target = [i for i in range(4) if i not in gone for j in range(wt[i])]
                assert [pool.draw(Pick(j),gone) for j in range(len(target))]==target
                n += len(target)
    return n


class CheckBook:
    def __init__(self,lang):
        code,alpha = L.TEXT[lang]
        sp = bytes([len(alpha)-1])
        words = bytes(code).split(sp)
        first = words[:len(words)//2]
        rest = words[len(first):]
        self.right = sp.join(rest)
        self.starts = []
        t = 0
        for w in rest:
            if t+28<=len(self.right):
                self.starts.append(t)
            t += len(w)+1
        b = book(lang)
        assert b.starts==self.starts and self.right==b.right
        # W811 sorts strings, including Å/Ä/Ö by Unicode code point.
        names = {w:''.join(alpha[c] for c in w) for w in set(first)}
        ids = {w:i for i,w in enumerate(sorted(set(first),key=names.get))}
        assert all(w+sp==b.lex.words[i] for w,i in ids.items())
        self.all, self.near, self.eligible = {},{},{}
        for n in (4,5):
            ordered = sorted(ids[w] for w in first if len(w)==n)
            ok = set()
            for w in set(first):
                if len(w)!=n:
                    continue
                nbr = sorted(ids[v] for j in range(n) for x in range(len(alpha)-1)
                             if x!=w[j] and (v:=w[:j]+bytes([x])+w[j+1:]) in ids)
                if len(nbr)>=3:
                    i = ids[w]
                    assert list(b.near[i].ids)==nbr
                    ok.add(i)
                    self.near[i] = []
                    for a in nbr:
                        self.near[i].extend([a]*b.wt[a])
            assert sorted(ok)==list(b.roots[n].ids)
            assert Counter(ordered)==Counter({i:b.wt[i] for i in set(ordered)})
            self.all[n] = ordered
            self.eligible[n] = [i for i in ordered if i in ok]

    def check(self, case):
        args = case.args
        assert rng(*args,'excerpt').choice(self.starts)==case.start
        prng = rng(*args,'roots')
        roots = [prng.choice(self.eligible[n]) for n in (4,5)]
        for arm in ('related','free'):
            g = rng(*args,arm)
            for n,r,col in zip((4,5),roots,zip(*case.pairs[arm])):
                assert col[0]==r
                choices = self.near[r] if arm=='related' else self.all[n]
                for x in col[1:]:
                    choices = [y for y in choices if y!=r]
                    r = g.choice(choices)
                    assert r==x
        prng = rng(*args,'edits')
        assert prng.sample(range(39),4)==list(case.cuts)
        for row,t in zip(case.segs['edited'],case.cuts):
            assert row[t]==prng.choice([x for x in range(case.K) if x!=case.template[t]])
        for arm in ARMS:
            text = case.text(arm)
            for p,row in enumerate(text):
                a = dict(WINDOW).get(p,0)-1
                if arm=='unmodified' or a<0:
                    assert row==case.base[p]
                else:
                    assert row[:a]+row[a+39:]==case.base[p][:a]+case.base[p][a+39:]
                    assert bytes(row[a:a+39])==case.segs[arm][list(dict(WINDOW)).index(p)]
        for p,q,spans,end in [(0,1,[(25,4),(33,4)],49),(6,8,[(21,4),(28,1),(32,3),(36,2),(41,1)],42)]:
            eq = {j for j in range(1,end+1) if case.base[p][j-1]==case.base[q][j-1]}
            assert eq.isdisjoint({j for c,n in spans for j in (c,c+n-1)})
            assert set(range(1,end+1))-eq<={j for c,n in spans for j in range(c,c+n)}
        assert case.base[0][49]!=case.base[1][49]


def exact(x,y):
    d = x+y
    v = min(1<<d,2*sum(comb(d,j) for j in range(min(x,y)+1)))
    p = v/(1<<d)
    if d:
        assert abs(binomtest(x,d).pvalue-p)<=1e-10*p
    return dict(discordant=d,numerator=str(v),p=p,passes=400*v<=1<<d)


def recompute(info):
    allowed = [[] for _ in range(5)]
    for loc,span,*m in info[1]:
        assert span>=28
        for j,mask in enumerate(m):
            n = 35 if j<3 else 39
            w = set()
            for u in range(n-27):
                start = tuple((p,c-u) for p,c in loc)
                if min(c for p,c in start)>=50 and all(c+n<=L.LENS[p] for p,c in start):
                    w.add(u)
            assert mask & ~sum(1<<u for u in w)==0
            if j in (0,3):
                assert mask.bit_count()==len(w)
            allowed[j].extend(tuple((p,c-u) for p,c in loc) for u in w if (mask>>u)&1)
    assert set(allowed[1])<=set(allowed[2])
    return (len(info[1]),bool(allowed[2]) and not allowed[1],bool(allowed[4]),WINDOW in allowed[4])


def run():
    t = Timer()
    toy = tiny()
    meta = [json.loads((OUT/f'route{i}.json').read_text()) for i in range(2)]
    assert meta[0]['cells']==meta[1]['cells'] and meta[0]['books']==meta[1]['books']
    books = {lang:CheckBook(lang) for lang in ('EN','FI')}
    results = {}
    for lang,act in CELLS:
        label = lang+str(act)
        a,b = [(TMP/f'{label}_{i}.json').read_bytes() for i in (0,1)]
        assert a==b
        rows = json.loads(a)
        assert len(rows)==1000
        stats = {arm:Counter() for arm in ARMS}
        summary = {arm:Counter() for arm in ARMS}
        controls, books_seen, pairs = Counter(),Counter(),Counter()
        compressed = []
        for i,trial in enumerate(rows):
            case = Case(lang,act,i)
            books[lang].check(case)
            controls.update(fails=case.fail,redo=case.redo)
            books_seen[case.start]+=1
            flags = []
            emitted = []
            assert len(trial)==len(ARMS)
            for arm,info in zip(ARMS,trial):
                for row in info[1]:
                    row[0] = tuple(map(tuple,row[0]))
                s = score(info)
                count,event,long,fixed = recompute(info)
                assert event==s['hard'] and long==s['any39']
                assert (event and fixed)==s['hard39_window']
                assert count==info[0][3]
                stats[arm].update(s)
                stats[arm].update(n=1,**{'p'+str(j):sum(row[j].bit_count() for row in info[1])
                                       for j in range(2,7)})
                d = summary[arm]
                d.update(dict(zip(('intervals','groups','triangles','anchors'),info[0])))
                d.update(fixed=fixed,checked=i<25 or long)
                for loc,span,*m in info[1]:
                    if [c-cc for (p,c),(pp,cc) in zip(loc,CORE)].count(loc[0][1]-63)==4 and \
                       list(dict(loc))==list(dict(CORE)):
                        d['shift'+str(loc[0][1]-63)]+=1
                if arm in ('related','free','shared'):
                    ct = model.encode(case.text(arm),case.key)
                    q = links(ct)
                    assert len(set(q))==1
                    assert len({pattern(ct[p][c-1:c+28]) for p,c in CORE})==1
                    d['exact_29']+=1
                flags.append(event)
                emitted.append([info[0],info[1]])
            pairs[str(int(flags[0]))+str(int(flags[1]))]+=1
            compressed.append(emitted)
        assert stats==meta[0]['cells'][label]
        save(label,compressed)
        tests = exact(pairs['10'],pairs['01'])
        for arm,c in stats.items():
            ci = binomtest(c['hard'],c['n']).proportion_ci(method='wilson')
            summary[arm] = dict(extra=summary[arm],interval=list(ci))
        small = all(stats[x]['hard']<=20 for x in ARMS[2:])
        p = stats['related']['hard']
        q = stats['free']['hard']
        results[label] = dict(arms=summary,paired=pairs,test=tests,
              controls=small,passes=small and p<=20 and q>=100 and tests['passes'],
              negative=small and p>=100,unique_starts=len(books_seen),redraws=controls)
        print(label,p,q,tests,small,t.end(),flush=True)
    verdict = ('TOOL' if all(r['passes'] for r in results.values()) else
               'NOTHING' if all(r['negative'] for r in results.values()) else 'UNCLEAR')
    save('audit',dict(cells=results,arms=ARMS,tiny=toy,verdict=verdict,timing=t.end()))
    print(verdict)


if __name__=='__main__':
    run()
