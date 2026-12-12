"""Full, band and adjacency-only finite source likelihoods."""
import json, math
from bisect import bisect_left
from collections import Counter, defaultdict
from math import comb
from time import perf_counter
from source import BOOK, Book, L, MASK, OUT, TMP, verse
from oracle import FULL, law
from oracle import C
from subprocess import Popen,PIPE
from itertools import combinations

def placement(n,k,y,mode):
    if k==0:
        return 1
    if mode=='list':
        return n-sum(y)
    if mode=='adj':
        runs = k-y
        return C(k-1,runs-1)*C(n-k+1,runs)
    return law(n,k)[y]

def check():
    for n in range(1,14):
        for k in range(n+1):
            a = Counter(tuple(y-x for x,y in zip(s,s[1:])) for s in combinations(range(n),k))
            for gaps,v in a.items():
                assert v==placement(n,k,gaps,'list')
            for j in range(max(k,1)):
                assert sum(v for gaps,v in a.items() if gaps.count(1)==j)==placement(n,k,j,'adj')

def census(stream,runs):
    s,pos = stream
    at = [i for i,c in enumerate(s) if c.isdigit()]
    gaps = [y-x for x,y in zip(at,at[1:])]
    tab = Counter()
    for x in pos:
        key = []
        for l,r in runs:
            a = bisect_left(at,l+x)
            b = bisect_left(at,r+x,a)
            key.append((b-a,tuple(gaps[a:b-1]) if b>a+1 else ()))
        tab[tuple(key)]+=1
    return tab

def collapse(tab,mode):
    out = defaultdict(Counter)
    for row,v in tab.items():
        counts,gs = zip(*row)
        vals = gs if mode=='list' else tuple(
            g.count(1) if mode=='adj' else sum(3<=x<=9 for x in g) for g in gs)
        out[counts][vals]+=v
    return out

def compare(w,d,runs,arm,mode):
    n = sum(sum(a.values()) for a in w.values())
    weights = {}
    for k,a in w.items():
        weights[k] = min(sum(a.values()),sum(d[k].values())) if arm=='D' else sum(a.values())
    total = sum(weights.values())
    assert total>0 and total<=n
    out = []
    for k,z in weights.items():
        if not z:
            continue
        den = math.prod(comb(r-l,j) for (l,r),j in zip(runs,k))
        x = sum(w[k].values())
        b = sum(d[k].values())
        for y,u in w[k].items():
            v = d[k][y]/b if arm=='D' else math.prod(
                placement(r-l,j,t,mode) for (l,r),j,t in zip(runs,k,y))/den
            out.append((z/total*u/x,z/total*v))
    return out

def halves(book):
    runs = verse(book.lang)
    words = book.info['words']
    streams = []
    for part in [runs[16:33],runs[33:]]:
        seq = sum(part,[])
        text = ['0' if w in words else w for w in seq]
        offsets = [0]
        for x in text:
            offsets.append(offsets[-1]+len(x))
        streams.append((''.join(text),offsets[:-max(L)]))
    return streams

def shared(a,b):
    v = [0,0,0,0]
    for k,c in a.items():
        enough = sum(max(0,x-1) for x in k)>=2
        for y,t in c.items():
            seen = y in b.get(k,{})
            v[0]+=t
            v[1]+=t*seen
            v[2]+=t*enough
            v[3]+=t*enough*seen
    return v

def run():
    check()
    cross = {}
    out = {}
    prev = json.loads((OUT/'power.json').read_text())
    for lang in BOOK:
        book = Book(lang)
        halves_streams = halves(book)
        modes = ['band','adj','list']
        for frame,mask in zip(('A','full'),(MASK,FULL)):
            data = defaultdict(list)
            for i,runs in enumerate(mask):
                w,d = [census(book.streams[arm],runs) for arm in 'WD']
                if frame=='A' and i>=4:
                    splits = [census(s,runs) for s in halves_streams]
                for mode in modes:
                    a,b = collapse(w,mode),collapse(d,mode)
                    for arm in 'RD':
                        data[f'{lang}_{frame}_{arm}_{mode}'].append(compare(a,b,runs,arm,mode))
                    if frame=='A' and i>=4:
                        left,right = [collapse(z,mode) for z in splits]
                        cross.setdefault(lang+'_'+mode,[]).append([shared(left,right),shared(right,left)])
            for name,panels in data.items():
                lines = [name]
                for table in panels[::-1]:
                    lines.append(str(len(table)))
                    lines.extend(f'{p} {q}' for p,q in table)
                p = Popen([str(TMP/'envelope')],stdin=PIPE,stdout=PIPE,text=True)
                result = p.communicate('\n'.join(lines)+'\n')[0]
                assert p.returncode==0 and len(result.splitlines())==2
                for line in result.splitlines():
                    key,l,h = line.split()
                    lo,hi = float(l),float(h)
                    assert lo-1e-10<=hi
                    if '_band_' in key:
                        z = prev[key.replace('_band_','_')]
                        assert z['lower']-1e-10<=hi and z['upper']+1e-10>=lo
                    out[key]=[lo,hi]
                print(result.strip(),flush=True)
    (OUT/'detail.json').write_text(json.dumps(dict(bounds=out,cross=cross),indent=2)+'\n')

if __name__=='__main__':
    t = perf_counter()
    run()
    print('elapsed',perf_counter()-t)
