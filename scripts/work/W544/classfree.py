"""One optional, arbitrarily placed prefix. Compare after removing its positions."""
from collections import Counter
import itertools
import random
import time
from screen import digest, verse, eyes, write, BULK, D, pairs
from replay import parse, canonical


def patterns(y):
    yield y
    for a in sorted(set(y)-{y[-1]}):
        yield [x for x in y if x!=a]


def distances(s,i,mark):
    last = -1
    prev = {}
    for j in range(i,min(i+135,len(s))):
        x = s[j]
        if mark and last==x//4:
            last = -1
            x = D
        else:
            last = x//4
        yield j-prev.get(x,j)
        prev[x]=j


class Trie:
    def __init__(self,panels):
        self.nodes = [{}]
        self.depth = [0]
        self.terminals = {}
        for h,y in enumerate(panels):
            for k,p in enumerate(patterns(y)):
                u = 0
                for d in distances(p,0,False):
                    if d not in self.nodes[u]:
                        self.nodes[u][d]=len(self.nodes)
                        self.nodes.append({})
                        self.depth.append(self.depth[u]+1)
                    u = self.nodes[u][d]
                self.terminals.setdefault(u,[]).append((h,k))

    def match(self,seq,i,mark):
        u = 0
        hits = []
        for d in distances(seq,i,mark):
            if d not in self.nodes[u]:
                return hits,u,d
            u = self.nodes[u][d]
            if u in self.terminals:
                hits.extend(self.terminals[u])
        return hits,u,255


def ref(tags,i,mark,n):
    t = tags[i:i+n]
    if mark:
        for j in range(1,len(t)):
            if t[j-1]!='D' and t[j-1][0]==t[j][0]:
                t[j]='D'
    return t


def controls():
    for trial in range(24):
        rng = random.Random(int(digest(f'W544|rare|{trial}'.encode()),16))
        mark = trial%2
        tags = [(rng.randrange(7),j%4) for j in range(90)]
        tags[4:8]=[(1,j) for j in range(4)]
        seq = [4*c+j for c,j in tags]
        t = ref(tags,0,mark,90)
        signs = dict(zip(dict.fromkeys(t),range(1,60)))
        y = []
        for x in t:
            if trial%3 and (not y or rng.randrange(19)==0):
                y.append(70)
            y.append(signs[x])
        assert all(x!=z for x,z in zip([66]+y,y))
        bad = y[:]
        # Corrupt at two separated repeated letters so stripping any one sign cannot rescue it.
        for j in (20,60):
            bad[j]=72+j//20
        for a,want in [(y,True),(bad,False)]:
            check = [k for k,p in enumerate(patterns(a)) if pairs(t,p)[1]==253]
            hits = Trie([a]).match(seq,0,mark)[0]
            assert bool(check)==want and check==[k for h,k in hits]


def scan(lang,ys,tree,mark):
    runs = verse(lang)
    hist = Counter()
    best = [-1]
    fits = []
    audit = bytearray()
    for r,s in enumerate(runs,1):
        for i in range(len(s)):
            hits,u,d = tree.match(s,i,mark)
            j = tree.depth[u]
            hist[j]+=1
            if j>best[0]:
                best=[j,r,i]
            fits.extend([r,i,h,k] for h,k in hits)
            audit.extend(u.to_bytes(2,'little'))
            audit.append(d)
    name = lang+str(mark)
    (BULK/(name+'.trie')).write_bytes(audit)
    # Independent first-occurrence comparison. Check the exact matching prefix
    # and disallow any extension; includes early endings and terminals.
    limit = best[0]+1
    prefixes = {b''}
    full = {}
    for h,y in enumerate(ys):
        for k,p in enumerate(patterns(y)):
            pat = canonical(p)
            full.setdefault(pat,[]).append((h,k))
            prefixes.update(pat[:j] for j in range(1,min(len(p),limit)+1))
    independent = []
    z = 0
    for r,tags in enumerate(parse(lang),1):
        for i in range(len(tags)):
            u = audit[z]+256*audit[z+1]
            z+=3
            j = tree.depth[u]
            p = canonical(ref(tags,i,mark,j+1))
            assert p[:j] in prefixes and (len(p)==j or p not in prefixes)
            if j>=min_width:
                for w in range(min_width,j+1):
                    independent.extend([r,i,h,k] for h,k in full.get(p[:w],[]))
    assert fits==independent and z==len(audit)
    return dict(best=best,hist=hist,fits=fits,bytes=z,sha256=digest(audit))


if __name__=='__main__':
    tic = time.perf_counter()
    controls()
    ys = eyes()
    tree = Trie(ys)
    widths = [len(p) for y in ys for p in patterns(y)]
    min_width = min(widths)
    results = dict(width=min_width,patterns=len(widths),nodes=len(tree.nodes))
    for lang,mark in itertools.product(('EN','FI'),[1,0]):
        a = scan(lang,ys,tree,mark)
        print(lang,mark,a['best'],len(a['fits']),time.perf_counter()-tic,flush=True)
        results[lang+str(mark)]=a
    write('classfree',results)
