"""Generate paired inserts with exact integer weights. No detector calls."""
from collections import Counter, defaultdict
from bisect import bisect_right
from itertools import accumulate
from functools import lru_cache
import ast
import re
import unicodedata
import numpy as np

from local825 import WORK
from data815 import L, model, base, CORE, stream, source

SEED = 20261203825
WINDOW = tuple((p,c-11) for p,c in CORE)
ARMS = ('related','free','unmodified','shared','edited')


def lexicon_class():
    # Keep the W811 representation and sorting without running W811/shared's setup.
    path = WORK/'W811/words.py'
    obj = ast.parse(path.read_text())
    obj.body = [x for x in obj.body if isinstance(x,ast.ClassDef) and x.name in ('Lexicon','Table')]
    scope = dict(np=np, defaultdict=defaultdict)
    exec(compile(obj,str(path),'exec'),scope)
    return scope['Lexicon']


Lexicon = lexicon_class()


def other_words(counts, ids, n, words):
    groups = defaultdict(list)
    for i in ids:
        w = words[i]
        for j in range(n):
            groups[j,w[:j]+w[j+1:]].append(i)
    graph = {i:[] for i in ids}
    for v in groups.values():
        for i in v:
            graph[i].extend(x for x in v if x!=i)
    for i,v in graph.items():
        v.sort()
        assert len(set(v))==len(v)
    return graph


class Pool:
    def __init__(self, ids, wt):
        self.ids = tuple(ids)
        self.ends = tuple(accumulate(wt[i] for i in ids))
        self.mass = self.ends[-1] if self.ends else 0
        self.wt = wt

    def draw(self, rng, omit=()):
        """Select remaining count-th token by adjusting past deleted intervals."""
        k = rng.randrange(self.mass-sum(self.wt[i] for i in omit))
        for i in sorted(omit):
            j = bisect_right(self.ids,i)-1
            assert j>=0 and self.ids[j]==i
            if k>=self.ends[j]-self.wt[i]:
                k += self.wt[i]
        i = self.ids[bisect_right(self.ends,k)]
        assert i not in omit
        return i


class Book:
    def __init__(self, lang):
        code,self.alpha = L.TEXT[lang]
        assert self.alpha=='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='FI' else '')+' '
        text = model.INPUT['kal_'+lang.lower()+'.txt'].read_text()
        tokens = re.findall('['+self.alpha[:-1]+']+',unicodedata.normalize('NFC',text).upper())
        assert ' '.join(tokens)==''.join(self.alpha[i] for i in code)
        m = len(tokens)//2
        self.lex = lex = Lexicon(Counter(tokens[:m]), self.alpha)
        self.wt = wt = list(map(int,lex.counts))
        self.right = bytes(map(self.alpha.index,' '.join(tokens[m:])))
        self.starts = [j for j in range(len(self.right)-27)
                       if not j or self.right[j-1]==len(self.alpha)-1]
        self.report = dict(first=m, second=len(tokens)-m, types=len(wt),
                           starts=len(self.starts), alphabet=self.alpha, words={})
        self.all, self.roots, self.near = {},{},{}
        for n in (4,5):
            ids = lex.lengths[n]
            graph = other_words(wt, ids, n, lex.labels)
            eligible = [i for i in ids if len(graph[i])>=3]
            self.all[n] = Pool(ids,wt)
            self.roots[n] = Pool(eligible,wt)
            for i in eligible:
                self.near[i] = Pool(graph[i],wt)
            self.report['words'][n] = dict(types=len(ids),tokens=self.all[n].mass,
                    eligible=len(eligible),mass=self.roots[n].mass,
                    degree=Counter(map(len,graph.values())),edges=sum(map(len,graph.values()))//2)
        self.ready = bool(self.starts and all(v.ids for v in self.roots.values()))

    def choose(self, args):
        start = stream(*args,'excerpt').choice(self.starts)
        rng = stream(*args,'roots')
        roots = [self.roots[n].draw(rng) for n in (4,5)]
        pairs = {}
        for arm in ('related','free'):
            rng = stream(*args,arm)
            cols = []
            for n,i in zip((4,5),roots):
                pool = self.near[i] if arm=='related' else self.all[n]
                used = [] if arm=='related' else [i]
                for _ in range(3):
                    used.append(pool.draw(rng,used))
                cols.append([i]+used[-3:])
            pairs[arm] = list(zip(*cols))
        return start,pairs

    def passage(self, start, pair):
        a,b = pair
        return self.lex.words[a]+self.lex.words[b]+self.right[start:start+28]


book = lru_cache(None)(Book)


def insert(tx, segments):
    assert len(segments)==4 and all(len(r)==39 for r in segments)
    out = [r[:] for r in tx]
    for (p,c),seg in zip(WINDOW,segments):
        out[p][c-1:c+38] = seg
    assert [len(r)+1 for r in out]==L.LENS
    return out


class Case:
    def __init__(self, lang, act, i, section=SEED):
        self.args = args = (section,lang,act,i)
        self.b = b = book(lang)
        self.K = K = len(b.alpha)
        self.base, self.fail, self.redo = source(lang,*args)
        assert not L.ATLAS and L.shared_prefix([[None]+r for r in self.base])==L.SPRE
        self.key = model.nc_key(K,stream(*args,'key'),act/100)
        self.start,self.pairs = b.choose(args)
        self.segs = {arm:[b.passage(self.start,w) for w in rows]
                     for arm,rows in self.pairs.items()}
        self.template = self.segs['related'][0]
        self.segs['shared'] = [self.template]*4
        rng = stream(*args,'edits')
        self.cuts = tuple(rng.sample(range(39),4))
        edit = [list(self.template) for _ in range(4)]
        for p,c in enumerate(self.cuts):
            base.change(edit,p,c+1,K,rng)
        self.segs['edited'] = list(map(bytes,edit))
        assert self.template==self.segs['free'][0]
        for arm in ('related','free'):
            for z in self.segs[arm]:
                assert z[10:]==self.template[10:] and z[4]==K-1
            for sl in (slice(4),slice(5,10)):
                spellings = [z[sl] for z in self.segs[arm]]
                assert len(set(spellings))==4
                if arm=='related':
                    assert all(sum(x!=y for x,y in zip(w,spellings[0]))==1 for w in spellings[1:])
        assert all([j for j,(x,y) in enumerate(zip(s,self.template)) if x!=y]==[t]
                   for s,t in zip(self.segs['edited'],self.cuts))

    def text(self, arm):
        return self.base if arm=='unmodified' else insert(self.base,self.segs[arm])
