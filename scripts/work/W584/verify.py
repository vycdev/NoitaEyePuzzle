"""Independent CSV replay and exact conditional moments. No screen imports."""
from pathlib import Path
import csv, json, hashlib, random, time
from itertools import permutations, product
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import comb, factorial, sqrt
from statistics import mean, pstdev

start=time.monotonic()
out=Path('results/work/W584')
d=json.loads((out/'screen.json').read_text())
panels=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
with open('data/derived/trigrams.csv') as f:
    rows=list(csv.DictReader(f))
pairs=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
alphabet=sorted({r['digits_base5'] for r in rows if int(r['index'])})
raw,indices,blocks,loc=[],[],[],[]
for name,seg in zip(panels,d['segments']):
    group=[r for r in rows if r['message']==name][1:]
    raw.append([r['digits_base5'] for r in group])
    key=name[0].upper()+name[-1]
    pool=[i for i in range(24,len(group)) if not any(
          label==key and a<=i<b for pair in pairs
          for label,(a,b) in zip(pair['bodies'],pair['coordinates']))]
    indices.append(pool)
    runs=[]
    for i in pool:
        if not runs or runs[-1][-1]+1!=i:
            runs.append([])
        runs[-1].append(i)
    assert seg==[[r[0],r[-1]+1] for r in runs]
    blocks.append(runs)
    loc.append([(i,group[i-1]['row_pair']!=group[i+1]['row_pair']) for i in pool
                if i-1 in pool and i+1 in pool])
assert alphabet[66]=='231'
def stream(key,i):
    return random.Random(int(hashlib.sha256(('W584|%s|%d'%(key,i)).encode()).hexdigest(),16))

def permute(z,g):
    for i in reversed(range(1,len(z))):
        j=g.randrange(i+1)
        z[i],z[j]=z[j],z[i]

def sample(key,i):
    g=stream(key,i)
    packet=[]
    for src,ids in zip(raw,indices):
        z=[src[j] for j in ids]
        x=src.copy()
        while True:
            permute(z,g)
            for k,j in enumerate(ids):
                x[j]=z[k]
            if not any(a==b for a,b in zip(x,x[1:])):
                break
        packet.append(x)
    return packet

def edit(packet):
    for x,runs in zip(packet,blocks):
        for run in runs:
            s=sorted(x[i] for i in run)
            w=[]
            while s:
                w.append(s.pop(0))
                if s:
                    w.append(s.pop())
            a,b=run[0],run[-1]+1
            if x[a-1]!=w[0] and (b==len(x) or x[b]!=w[-1]) and all(u!=v for u,v in zip(w,w[1:])):
                x[a:b]=w

def compare(packet,details=False):
    a=b=0
    table=[]
    for x,centers in zip(packet,loc):
        row=[[0,0],[0,0]]
        for j,k in centers:
            l,m,r=x[j-1],x[j],x[j+1]
            if l!=r:
                b+=1
                turn=not (l<m<r or r<m<l)
                a+=turn
                if details:
                    row[k][0]+=turn
                    row[k][1]+=1
        table.append(row)
    if details:
        assert table==d['eye']['counts']
    return [a,b]

def audit(tag,p,ref,n):
    obs=compare(p,tag=='eye')
    assert obs==ref['total']
    tails=[]
    for arm in ['N','R']:
        stats=[]
        key=tag+'-'+arm
        for i in range(n):
            if arm=='N':
                y=sample(key,i)
            else:
                z=alphabet[:66]+alphabet[67:]
                permute(z,stream(key,i))
                chart=dict(zip(alphabet,z[:66]+['231']+z[66:]))
                y=[[chart[v] for v in x] for x in p]
            stats.append(compare(y))
        if tag=='eye':
            assert stats==json.loads((out/(arm+'.json')).read_text())
        fs=[F(*v) for v in stats]
        h=sum(v>=F(*obs) for v in fs)
        assert h==ref[arm]['ge']
        tails.append(F(1+h,n+1))
    assert ref['hit']==(max(tails)<=F(1,20) and min(tails)<=F(1,40))

def pattern(t,fixed):
    lookup={fixed:-1}
    return tuple(lookup.setdefault(v,len(lookup)-1) for v in t)

@lru_cache(None)
def prob(code,n,anchor):
    k=max(code)+1
    total=F()
    for order in permutations(range(k)):
        # order[i] is the relative rank of the ith distinct movable name.
        for b in (range(k+1) if -1 in code else [0]):
            vals=[2*b-1 if j==-1 else 2*order[j] for j in code]
            if all((vals[j]-vals[j+1])*(vals[j+2]-vals[j+1])>0 for j in range(0,len(vals),3)):
                total+=F(comb(anchor,b)*comb(n-1-anchor,k-b),comb(n-1,k)) if -1 in code else 1
    return F(total,factorial(k))

def moments(triples,n,anchor,fixed):
    def expectation(items):
        freq=Counter(pattern(t,fixed) for t in items)
        return sum(mult*prob(c,n,anchor) for c,mult in freq.items())
    mu=expectation(triples)
    m2=expectation(a+b for a,b in product(triples,repeat=2))
    return mu,m2-mu**2

tiny=[(0,1,2),(2,3,4),(1,3,0),(5,4,0),(2,1,0),(3,2,4)]
for fixed in range(6):
    v=[sum((p[b]>p[a])==(p[b]>p[c]) for a,b,c in tiny)
       for p in permutations(range(6)) if p[fixed]==fixed]
    m=F(sum(v),len(v))
    assert moments(tiny,6,fixed,fixed)==(m,F(sum(i*i for i in v),len(v))-m*m)
t=[tuple(x[j-1:j+2]) for x,cs in zip(raw,loc) for j,_ in cs if x[j-1]!=x[j+1]]
mu,var=moments(t,83,66,'231')
summary=dict(mu=str(mu),variance=str(var),fraction=float(mu)/len(t),sd=sqrt(var)/len(t),
             fixed_triples=sum('231' in a for a in t),eligible=len(t))
print(summary,flush=True)
for arm in ('neg','pos'):
    for i,ref in enumerate(d[arm]):
        p=sample(arm,i)
        if arm=='pos':
            edit(p)
        audit(arm+str(i),p,ref,199)
audit('eye',raw,d['eye'],999)
summary.update(surrogates=48*398+1998,seconds=time.monotonic()-start)
(out/'verify.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
