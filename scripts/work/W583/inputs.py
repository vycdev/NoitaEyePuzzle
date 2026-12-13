import csv, json, sys, random, hashlib, re
from collections import Counter
from pathlib import Path
sys.path.insert(0,'scripts')
import corpus

out=Path('results/work/W583')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
L=[98,102,117,101,136,123,118,119,113]
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W583|{arm}|{i}'.encode()).digest(),'big'))

def load():
    data=corpus.load()
    with open('data/derived/trigrams.csv') as f:
        rows=iter(list(csv.reader(f))[1:])
    vals=[]
    for name,n in zip(corpus.NAMES,L):
        z=data[name]
        assert corpus.triangles(z['rows'])==z['trigrams']
        v=[]
        for k,(a,b) in enumerate(zip(z['rows'][::2],z['rows'][1::2])):
            assert len(a)+len(b) in range(3,3*100,3)
            for i in range((len(a)+len(b))//3):
                j=i//2*3
                d=[b[j+2],b[j+1],a[j+2]] if i%2 else [a[j],a[j+1],b[j]]
                s=''.join(map(str,d))
                x=int(s,5)
                assert next(rows)==[name,str(len(v)),str(k),['up','down'][i%2],s,str(x)]
                v.append(x)
        assert v==z['values'] and len(v)==n+1
        vals.append(v[1:])
    assert next(rows,None) is None
    abc=sorted(set(sum(vals,[])))
    assert len(abc)==83
    p=[[abc.index(x) for x in v] for v in vals]
    assert all(v[0]==66 and clean(v) for v in p)
    return p

def clean(v):
    return all(a!=b for a,b in zip(v,v[1:]))

atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
assert len(atlas)==18
free=[]; starts=[]; runs=[]; packs=[]
for name,n in zip(names,L):
    f=set(range(24,n))
    for row in atlas:
        for b,(l,h) in zip(row['bodies'],row['coordinates']):
            assert b in names and 0<=l<h<=L[names.index(b)]
            if b==name:f.difference_update(range(l,h))
    free.append(sorted(f))
    starts.append(sorted(i for i in f if i+1 in f))
    runs.append([(m.start(),m.end()) for m in re.finditer('1+',''.join(str(int(i in f)) for i in range(n)))])
    packs.append(sum((h-l)//2 for l,h in runs[-1]))
    dp=[0,0]
    for i in range(1,n):
        dp.append(max(dp[-1],dp[-2]+int(i-1 in starts[-1])))
    assert dp[-1]==packs[-1]
assert sum(map(len,starts))==429

def hist(p):
    return [Counter(v[i] for i in ix) for v,ix in zip(p,free)]

def shuffle(p,r):
    q=[]
    for v,ix in zip(p,free):
        w=v.copy()
        a=[v[i] for i in ix]
        for _ in range(100000):
            r.shuffle(a)
            for i,x in zip(ix,a):w[i]=x
            if clean(w):break
        else:raise RuntimeError('shuffle cap')
        q.append(w)
    return q

def eligible(p,j):
    w=hist(p)[j+1]
    return sorted({(p[j][i],p[j][i+1]) for i in starts[j] if w[p[j][i]] and w[p[j][i+1]]})

if __name__=='__main__':
    p=load()
    h=hist(p)
    report={}
    for j,b in enumerate(names):
        z=report[b]=dict(runs=runs[j],sites=len(free[j]),edges=len(starts[j]),packing=packs[j])
        if j%2==0 and j<8:
            shared=h[j]&h[j+1]
            c=sum(shared.values())
            m=max(shared.values(),default=0)
            z.update(common=c,largest=m,bound=min(c//2,c-m,packs[j+1],len(starts[j])),eligible=len(eligible(p,j)))
        print(b,z)
    (out/'bounds.json').write_text(json.dumps(report,indent=2)+'\n')
