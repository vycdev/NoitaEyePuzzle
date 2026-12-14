"""Follow-up 2. Equality partitions of whole blocks in the two triples."""
from common import *
from algebra import *
from collections import Counter, defaultdict
from functools import lru_cache

TRIPLES=((0,1,2),(6,7,8))
EDGE=list(itertools.combinations(range(3),2))
MECH=[('D9',1),('D9',3),('D',1),('D',3)]


def slots(route):
    if route=='a':
        wires,decks,_=p.inputs()
        return [np.array([y[:90] for y in p.ranks(decks[name],start,wires)],np.int16).reshape(9,30,3)
                for name,start in MECH]
    wires=p.w.load_trigrams()
    out=[]
    for name,start in MECH:
        b,_=ind.shuffle(83,234899046,9 if name=='D9' else 82)
        all_y=[ind.read_slots(b,start,w) for w in wires]
        assert all(ind.write_slots(b,w[:start],y)==w for w,y in zip(wires,all_y))
        out.append(np.asarray([y[:90] for y in all_y]).reshape(9,30,3))
    return out


def prefixes(text,chars,route):
    if route=='a':
        # Store only one copy of each substring key.
        first={}
        groups={}
        for i in range(len(text)-119):
            key=text[i:i+chars]
            if key in first:
                groups.setdefault(first[key],[first[key]]).append(i)
            else:
                first[key]=i
        return sorted(groups.values())
    stream=np.frombuffer(text,np.uint8)
    view=np.lib.stride_tricks.sliding_window_view(stream,chars)[:len(text)-119]
    keys=view.view(f'V{chars}').reshape(-1)
    order=np.argsort(keys,kind='stable')
    repeat=np.flatnonzero(keys[order[1:]]==keys[order[:-1]])
    groups=[]
    for r in np.split(repeat,np.flatnonzero(np.diff(repeat)>1)+1):
        if len(r):
            groups.append(sorted(map(int,order[r[0]:r[-1]+2])))
    return sorted(groups)


def eq_a(text,i,j):
    if i==j:
        return (1<<30)-1
    return sum(1<<k for k in range(30) if text[i+4*k:i+4*k+4]==text[j+4*k:j+4*k+4])


def eq_b(words,i,j):
    return int.from_bytes(np.packbits(words[i:i+120:4]==words[j:j+120:4],bitorder='little'),'little')


def card(a,b):
    return min(a,b)*82+max(a,b)


def allowed_a(y,z):
    # Return equality mask -> allowed forced pair (or None), forbidden pairs.
    base=0
    more=defaultdict(int)
    for k,(u,v) in enumerate(zip(y.tolist(),z.tolist())):
        labels={card(a,b) for a,b in zip(u,v) if a!=b}
        if not labels:
            base|=1<<k
        if len(labels)==1:
            more[labels.pop()]|=1<<k
    d={base:(None,frozenset(more))}
    for c,mask in more.items():
        d[base|mask]=(c,frozenset())
    return d


def allowed_b(y,z):
    # Try explicit collapses: only pairs differing at some clock can matter.
    pairs=set()
    for a,b in zip(y.flat,z.flat):
        if a!=b:
            pairs.add(tuple(sorted((int(a),int(b)))))
    def bits(a,b):
        return int(''.join('1' if flag else '0' for flag in np.all(a==b,axis=1)[::-1]),2)
    ref=bits(y,z)
    merge={}
    for i,j in pairs:
        val=bits(np.where(y==j,i,y),np.where(z==j,i,z))
        if val!=ref:
            assert val not in merge
            merge[val]=card(i,j)
    d={ref:(None,frozenset(merge.values()))}
    d.update({m:(c,frozenset()) for m,c in merge.items()})
    return d


def combine(items):
    force=None
    bad=set()
    for item in items:
        if item is None:
            return None
        a,b=item
        if a is not None:
            if force is not None and force!=a:
                return None
            force=a
        bad.update(b)
    if force in bad or len(bad)==3321:
        return None
    return (force,frozenset(bad))


class Equality:
    def __init__(self,route,text,y):
        self.route=route
        self.text=text
        self.y=y
        fn=allowed_a if route=='a' else allowed_b
        self.rules={(i,j):fn(y[i],y[j]) for i,j in itertools.combinations(range(len(y)),2)}
        words=np.lib.stride_tricks.sliding_window_view(np.frombuffer(text,np.uint8),4).view('V4').ravel()
        self.same=(lambda i,j:eq_a(text,i,j)) if route=='a' else (lambda i,j:eq_b(words,i,j))

    def length(self,panels):
        # Use the shared raw prefix, even when one more block could merge.
        return next((k*4 for k in range(30)
                    if len({tuple(self.y[i,k]) for i in panels})>1),120)

    def patterns(self,panels):
        rules=[self.rules[panels[i],panels[j]] for i,j in EDGE]
        if self.route=='a':
            return sorted(keys for keys in itertools.product(*rules)
                          if combine([r[k] for r,k in zip(rules,keys)]) is not None)
        patterns=set()
        # Explicitly merge one of the 3321 pairs in the nine output slots.
        y=self.y[list(panels)]
        for i,j in itertools.combinations(range(82),2):
            z=np.where(y==j,i,y)
            patterns.add(tuple(int.from_bytes(np.packbits(np.all(z[x]==z[w],axis=1),
                                                        bitorder='little'),'little')
                               for x,w in EDGE))
        return sorted(patterns)

    def histogram(self,groups,patterns):
        trials=sum(len(g)**2 for g in groups)
        assert trials<=CAP
        relevant=set(itertools.chain(*patterns))
        hist=Counter()
        for g in groups:
            n=len(g)
            if n<3 and all(max(p)<(1<<30)-1 for p in patterns):
                continue
            if self.route=='a':
                graph={k:[0]*n for k in relevant}
                for i,u in enumerate(g):
                    for j in range(i,n):
                        m=self.same(u,g[j])
                        if m in relevant:
                            graph[m][i]|=1<<j
                            graph[m][j]|=1<<i
                for a,b,c in patterns:
                    for i,edges in enumerate(graph[a]):
                        while edges:
                            bit=edges&-edges
                            hist[a,b,c]+=(graph[b][i]&graph[c][bit.bit_length()-1]).bit_count()
                            edges^=bit
            else:
                masks=np.array([[self.same(i,j) for j in g] for i in g])
                mat={v:(masks==v).astype(np.int32) for v in relevant if np.any(masks==v)}
                for a,b,c in patterns:
                    if a in mat and b in mat and c in mat:
                        hist[a,b,c]+=int(np.sum((mat[a] @ mat[c])*mat[b]))
        return trials,[hist[k] for k in patterns]


def corpus(route):
    texts=p.books() if route=='a' else books_b()
    for lang,book in enumerate(texts):
        for spaces in [1,0]:
            raw=book if spaces else book.replace(' ','')
            yield lang,spaces,bytes(p.ALPHA[lang].index(c) for c in raw)


def enumerate_triples(route):
    start=time.process_time()
    rows=[]
    for lang,spaces,text in corpus(route):
        cache={}
        for m,y in enumerate(slots(route)):
            eq=Equality(route,text,y)
            triple=[]
            for panels in TRIPLES:
                length=eq.length(panels)
                if length not in cache:
                    cache[length]=prefixes(text,length,route)
                groups=cache[length]
                bound=sum(len(g)**3 for g in groups)
                patterns=eq.patterns(panels)
                key=length,tuple(patterns)
                if key not in cache:
                    cache[key]=eq.histogram(groups,patterns)
                trials,hist=cache[key]
                triple.append([length,len(groups),bound,sum(hist),list(zip(patterns,hist)),trials])
            rows.append([lang,spaces,m,triple])
            print(lang,spaces,m,[r[:4]+r[5:] for r in triple],triple[0][3]*triple[1][3],flush=True)
    save('openings_'+route,dict(rows=rows,fields='lang spaces mechanics [(shared_length, groups, ordered, compatible, mask_histogram, pair_bound) x2]',
         cpu=time.process_time()-start))


def controls():
    rng=random.Random(751)
    n=0
    for ay,az in itertools.product(itertools.product(range(3),repeat=3),repeat=2):
        a,b=np.array([ay]),np.array([az])
        r=allowed_a(a,b)
        assert r==allowed_b(a,b)
        for i,j in itertools.combinations(range(3),2):
            u,v=[[i if x==j else x for x in seq] for seq in (ay,az)]
            for mask in (0,1):
                f=r.get(mask)
                ok=f is not None and f[0] in (None,card(i,j)) and card(i,j) not in f[1]
                assert ok==(mask==int(u==v))
                n+=1
    assert all(np.array_equal(a,b) for a,b in zip(slots('a'),slots('b')))
    for lang,space,t in corpus('a'):
        for length in (24,28,32):
            # Real overlapping repeated blocks and two deliberately planted copies.
            excerpt=t[:2000]+t[5:125]+t[5:65]+t[900:960]
            ga=prefixes(excerpt,length,'a')
            gb=prefixes(excerpt,length,'b')
            assert ga==gb and any({5,2000,2120}<=set(g) for g in ga)
            words=np.lib.stride_tricks.sliding_window_view(np.frombuffer(excerpt,np.uint8),4).view('V4').ravel()
            for g in ga:
                for i,j in itertools.product(g,repeat=2):
                    assert eq_a(excerpt,i,j)==eq_b(words,i,j)
    print(n)
    save('opening_checks',dict(collapse_checks=n,group_tests=12))


if __name__=='__main__':
    if sys.argv[1]=='controls':
        controls()
    else:
        enumerate_triples(sys.argv[1])
