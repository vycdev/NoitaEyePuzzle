"""Finite ordered word pairs and exact suffix sampling. Positions include c0."""
from collections import defaultdict, Counter
from itertools import accumulate, product
from bisect import bisect_right
from time import perf_counter
import numpy as np
from shared import B, F, book, rng


class Lexicon:
    def __init__(self, counts, alphabet):
        self.alpha = alphabet
        self.space = bytes([len(alphabet)-1])
        self.labels = sorted(counts)
        self.words = [bytes(map(alphabet.index,s))+self.space for s in self.labels]
        self.counts = np.array([counts[w] for w in self.labels],dtype=np.int64)
        self.lengths = defaultdict(list)
        for i,s in enumerate(self.labels):
            self.lengths[len(s)].append(i)
        self.cache = {}

    def table(self,n,fixed,diff):
        """Generate pairs within equal spelling groups, then test required differences."""
        key = (n,fixed,diff)
        if key in self.cache:
            return self.cache[key]
        groups = defaultdict(list)
        for i in self.lengths[n]:
            w = self.words[i]
            groups[bytes(w[j] for j in fixed)].append(i)
        active = [g for g in groups.values() if len(g)>1 or not diff]
        if not active:
            self.cache[key] = None
            return
        sizes = np.array(list(map(len,active)),np.int64)
        ids = np.array([i for g in active for i in g],np.int32)
        total = sizes**2
        offset = np.repeat(sizes.cumsum()-sizes,total)
        z = np.arange(total.sum()) - np.repeat(total.cumsum()-total,total)
        den = np.repeat(sizes,total)
        a,b = ids[offset+z//den],ids[offset+z%den]
        for j in diff:
            ch = np.zeros(len(self.words),np.uint8)
            ch[ids] = [self.words[i][j] for i in ids]
            keep = ch[a]!=ch[b]
            a,b = a[keep],b[keep]
        value = None
        if len(a):
            weights = self.counts[a]*self.counts[b]
            # Upper bound is the number of ordered token pairs.
            assert int(self.counts.sum())**2 < 2**63
            value = Table(a,b,weights)
        self.cache[key] = value
        return value


class Table:
    def __init__(self,a,b,weights):
        self.a,self.b = a,b
        self.cum = weights.cumsum()
        self.mass = int(self.cum[-1])

    def pick(self,g):
        i = self.cum.searchsorted(g.randrange(self.mass),side='right')
        return int(self.a[i]),int(self.b[i])


class Paths:
    def __init__(self,lex,lo,end,edits):
        self.lex,self.lo,self.end,self.edits = lex,lo,end,edits
        inside = {i for c,w in edits for i in range(c,c+w)}
        require = {i for c,w in edits for i in (c,c+w-1)}
        self.edges = {}
        self.suffix = suffix = Counter({end+1:1})
        self.count = count = Counter({end+1:1})
        self.cum = {}
        for i in range(end,lo-1,-1):
            opts = []
            for n in sorted(lex.lengths):
                stop = i+n
                if stop in require or not suffix[stop+1]:
                    continue
                fixed = tuple(j for j in range(n) if i+j not in inside)
                diff = tuple(j for j in range(n) if i+j in require)
                tab = lex.table(n,fixed,diff)
                if tab is not None:
                    opts.append((stop+1,tab))
                    count[i] += len(tab.a)*count[stop+1]
            self.edges[i] = opts
            self.cum[i] = list(accumulate(tab.mass*suffix[j] for j,tab in opts))
            if opts:
                suffix[i] = self.cum[i][-1]
        self.prefix = pre = Counter({lo:1})
        for i,opts in sorted(self.edges.items()):
            for j,tab in opts:
                pre[j] += pre[i]*tab.mass
        assert pre[end+1]==suffix[lo]

    def draw(self,g,trace=None):
        i = self.lo
        words = self.lex.words
        a,b = [],[]
        while i<=self.end:
            k = bisect_right(self.cum[i],g.randrange(self.suffix[i]))
            j,tab = self.edges[i][k]
            u,v = tab.pick(g)
            if trace is not None:
                trace.append((i,j,u,v))
            a.append(words[u])
            b.append(words[v])
            i = j
        return b''.join(a), b''.join(b)

    def supports(self):
        lex = self.lex
        z = self.suffix[self.lo]
        ans = dict(mass=z,paths=self.count[self.lo],endpoints={})
        if not z:
            return ans
        for c,w in self.edits:
            # Marginalise over every possible location of the word covering each endpoint.
            for e in sorted({c,c+w-1}):
                ids,wt = [],[]
                split = 0
                total = 0
                for i in range(self.lo,e+1):
                    if not self.prefix[i]:
                        continue
                    for j,t in self.edges[i]:
                        if j<=e:
                            continue
                        mult = self.prefix[i]*self.suffix[j]
                        total += mult*t.mass
                        if i>c or j-1<=c+w-1:
                            split += mult*t.mass
                        ids.append(t.a.astype(np.int64)*len(lex.words)+t.b)
                        wt.append((lex.counts[t.a]*lex.counts[t.b])*(mult/z))
                assert total==z
                distinct,inv = np.unique(np.concatenate(ids),return_inverse=True)
                p = np.bincount(inv,weights=np.concatenate(wt))
                assert abs(p.sum()-1)<1e-10
                top = []
                for k in np.argsort(-p,kind='stable')[:5]:
                    a,b = divmod(int(distinct[k]),len(lex.words))
                    top.append([lex.labels[a],lex.labels[b],float(p[k])])
                ans['endpoints'][e] = dict(pairs=len(p),positioned=sum(map(len,ids)),
                    split=split/z,top=top,eff=float(1/(p@p)),top10=float(np.sort(p)[-10:].sum()))
        return ans


def windows(lex):
    return [Paths(lex,17,end,edits) for q,end,edits in F['SPLICE'].values()]


def enumerate_small():
    """Generate legal strings first, then compare full strings, no prefix tests."""
    g = rng('toy')
    checks = Counter()
    for trial in range(90):
        words = ['A','B','AA','AB','BA','BB','ABA','BAB','BBB','ABAA']
        f = {w:g.randrange(1,6) for w in g.sample(words,g.randrange(2,11))}
        lex = Lexicon(f,'AB ')
        end = g.randrange(4,11)
        # Some instances force spaces to be wrong, forbid any change or split an edit.
        if trial%3==0:
            edits=[(1,4)]
        elif trial%3==1:
            edits=[(1,1),(end-1,1)]
        else:
            c = g.randrange(1,end+1)
            edits=[(c,g.randrange(1,end-c+2))]
        tree = Paths(lex,1,end,edits)
        by_shape = defaultdict(list)
        def walk(s,shape,mass):
            if len(s)==end:
                by_shape[shape].append((s,mass))
            for w in f:
                if len(s)+len(w)<end:
                    walk(s+w+' ',shape+(len(w),),mass*f[w])
        walk('',(),1)
        ref = {}
        edge = {k-1 for i,n in edits for k in (i,i+n-1)}
        allow = {k-1 for i,n in edits for k in range(i,i+n)}
        for rows in by_shape.values():
            for (s,m),(t,n) in product(rows,repeat=2):
                change = {i for i,(a,b) in enumerate(zip(s,t)) if a!=b}
                if edge <= change <= allow:
                    ref[s,t] = m*n
        got = {}
        def expand(i,s,t,val):
            if i>end:
                assert (s,t) not in got
                got[s,t]=val
                return
            for j,tab in tree.edges[i]:
                for a,b,v in zip(tab.a,tab.b,np.diff(tab.cum,prepend=0)):
                    expand(j,s+lex.labels[a]+' ',t+lex.labels[b]+' ',val*int(v))
        expand(1,'','',1)
        assert ref == got and tree.suffix[1] == sum(ref.values()) and tree.count[1]==len(ref)
        checks['strings']+=len(ref)
        checks['nonempty' if ref else 'empty']+=1
        if ref:
            for _ in range(40):
                u,v = tree.draw(g)
                assert tuple(''.join(lex.alpha[i] for i in z) for z in (u,v)) in ref
                checks['draws']+=1
    return checks


if __name__ == '__main__':
    t = perf_counter()
    result = dict(tiny=enumerate_small())
    for lang in B.LANG:
        cnt,right,alpha = book(lang)
        trees = windows(Lexicon(cnt,alpha))
        result[lang]=[a.supports() for a in trees]
        for r in result[lang]:
            print(lang,r['paths'], {e:(v['pairs'],v['top'][0],v['split']) for e,v in r['endpoints'].items()})
    result['seconds'] = perf_counter()-t
    print(result['tiny'],result['seconds'])
    B.dump('support',result)
