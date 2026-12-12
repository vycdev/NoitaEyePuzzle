"""Upper bounds for aligned exact post-opening spans in independent Euler proposals."""
from collections import Counter,defaultdict
from itertools import product,groupby
from math import prod,factorial
from fractions import Fraction
import time
from draws import *
import euler_support as es


def marked(seq,edges,path):
    target = Counter(zip(path,path[1:]))
    if any(v>edges[k] for k,v in target.items()):
        return 0
    residual = edges-target
    special = path[0],path[-1]
    residual[special]+=1
    root = seq[-1]
    out = Counter()
    for (a,b),m in residual.items():
        out[a]+=m
    vertices = sorted(set(out)-{root})
    matrix = [[(out[a] if a==b else 0)-residual[a,b] for b in vertices] for a in vertices]
    trees = es.bareiss(matrix)
    assert trees>=0 and trees%2147483647==es.modular_det(matrix,2147483647)
    numer = trees*factorial(out[root])*prod(factorial(out[a]-1) for a in vertices)
    q,r = divmod(numer*residual[special],prod(map(factorial,residual.values())))
    assert r==0
    return q


def tiny():
    groups = defaultdict(list)
    for x in product(range(3),repeat=7):
        groups[x[0],tuple(sorted(zip(x,x[1:])))].append(x)
    checks=0
    for (_,pairs),xs in groups.items():
        seq = xs[0]
        edges = Counter(pairs)
        counts = Counter(x[i:j] for x in xs for i in range(len(x)) for j in range(i+2,len(x)+1))
        for path,n in counts.items():
            assert marked(seq,edges,path)==n
            checks+=1
        for path in product(range(3),repeat=3):
            if path not in counts:
                assert marked(seq,edges,path)==0
                checks+=1
    return checks


def paths(plain,u,v,L,edges):
    found = set()
    for i in range(25,len(plain)-15-L+1):
        a,b = i+max(u,v),i+L+min(u,v)
        def step(t):
            return ((plain[t-u]&1)+(plain[t-v]&~1)+17*t)%82
        x = step(a)
        for initial in (x,x+1):
            p = [initial]
            for t in range(a+1,b):
                k = step(t)
                z = k+(k>=p[-1])
                if not edges[p[-1],z]:
                    break
                p.append(z)
            else:
                # Replay every admitted candidate by explicit predecessor lists.
                prev = 82 if initial==x else 0
                for t,z in enumerate(p,a):
                    r = (audit.CHART[prev].index(z)-17*t)%82
                    assert r//2==plain[t-v]//2 and r%2==plain[t-u]%2
                    prev = z
                found.add(tuple(p))
    return found


def body(plain,row,L):
    seq = row[24:]
    edges = Counter(zip(seq,seq[1:]))
    den = es.trail_count(seq)
    cache = {}
    nums = []
    for u,v in running.ORDERS:
        selected = paths(plain,u,v,L,edges)
        for p in selected:
            if p not in cache:
                cache[p] = marked(seq,edges,p)
        nums.append(min(den,sum(cache[p] for p in selected)))
    return dict(count=len(cache),den=den,nums=nums)


def bound(data):
    den = prod(t['den'] for t in data)
    vals = []
    for j in range(256):
        counts = [1,0,0]
        for t in data:
            yes = t['nums'][j]
            no = t['den']-yes
            counts = [counts[i]*no+(counts[i-1]*yes if i else 0) for i in range(3)]
        vals.append(den-sum(counts))
    return dict(num=sum(vals),den=den,single=min(1.,sum(vals)/den),budget=min(1.,512*sum(vals)/den),
                nonzero=sum(v>0 for v in vals),body=data)


def scan(plain,o):
    if not o:
        return None
    y = o['text']
    def longest(a,b):
        flags = [x==z for x,z in zip(a[25:-15],b[25:-15])]
        return max([len(list(g)) for k,g in groupby(flags) if k]+[0])
    return [longest(a,b) for a,b in zip(plain,y)]


if __name__=='__main__':
    began=time.process_time()
    checks=tiny()
    report=[]
    for i,c in enumerate(generate(samples.load_books(),'development',False)):
        plain = c['plain']
        outputs = [read(OUT/'exchange.json')['cases'][i]['result']]
        outputs += [x['result'] for x in read(OUT/'local.json')['cases'][i]['controls']]
        outputs += read(OUT/'development.json')['cases'][i]['results'][1:]
        item = dict(scans=[scan(plain,x['offer']) for x in outputs])
        for L in (32,48):
            data=[body(b,w,L) for b,w in zip(plain,c['wire'])]
            val=bound(data)
            print(i,L,val['nonzero'],val['single'],val['budget'],flush=True)
            item[str(L)]=val
        report.append(item)
    write(OUT/'retained.json',dict(tiny=checks,cases=report,cpu=time.process_time()-began))
