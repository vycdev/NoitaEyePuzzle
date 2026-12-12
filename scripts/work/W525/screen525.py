"""Run from repository root with python3 -B. Only target() reads E."""
import sys, random, hashlib, json, math, time
from pathlib import Path
from collections import Counter
sys.path.insert(0,'scripts/work/W501')
import source as s

OUT=Path('results/work/W525')
def rng(tag,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W525|{tag}|{i}'.encode()).digest(),'big'))

def segments(p,mask=s.MASK):
    for j,(row,runs) in enumerate(zip(p,mask)):
        for a,b in runs:
            yield j,row[a:b]

def features(p,mask=s.MASK):
    counts=Counter()
    panels=Counter()
    ret=set()
    for j,row in enumerate(p):
        seen=set()
        for a,b in mask[j]:
            v=row[a:b]
            edges=list(zip(v,v[1:]))
            counts.update(edges)
            seen.update(edges)
            ret.update((x,y) for x,y,z in zip(v,v[1:],v[2:]) if x==z)
        panels.update(seen)
    return [sum(c>1 for c in counts.values()),sum(x<y and (y,x) in counts for x,y in counts),
            len(ret),sum(c>1 for c in panels.values())]

def replay(p,mask=s.MASK):
    # Reverse runs. Build frequency, panel bit mask and immediate-backtrack matrices.
    freq=bytearray(83**2)
    seen=[0]*(83**2)
    back=bytearray(83**2)
    touched=[]
    for j,r in segments(p,mask):
        for i in range(len(r)-1,0,-1):
            k=r[i]*83+r[i-1]
            if freq[k]==0:
                touched.append(k)
            freq[k]+=1
            seen[k]|=1<<j
            if i>=2 and r[i-2]==r[i]:
                back[k]=1
    return [sum(freq[k]>=2 for k in touched),
            sum(freq[k%83*83+k//83]>0 for k in touched)//2,
            back.count(1),sum(seen[k]&(seen[k]-1)!=0 for k in touched)]

def shuffle(p,r,free=s.FREE):
    out=[]
    for row,idx in zip(p,free):
        v=row.copy()
        pool=[v[i] for i in idx]
        for _ in range(100000):
            r.shuffle(pool)
            for i,x in zip(idx,pool):
                v[i]=x
            if all(x!=y for x,y in zip(v,v[1:])):
                break
        else:
            raise RuntimeError('N cap')
        out.append(v)
    return out

def measure(p,r):
    raw=[]
    for i in range(100):
        v=shuffle(p,r) if i else p
        f=features(v)
        assert f==replay(v)
        raw.append(f)
    sums=list(map(sum,zip(*raw[1:])))
    ss=[sum(x*x for x in col) for col in zip(*raw[1:])]
    z=[]
    for x,a,b in zip(raw[0],sums,ss):
        d=99*b-a*a
        z.append((99*x-a)/math.sqrt(d) if d else None)
    # Independent centering with two-pass variance.
    for v,col in zip(z,zip(*raw)):
        mu=sum(col[1:])/99
        sd=math.sqrt(sum((x-mu)**2 for x in col[1:])/99)
        assert (v is None and not sd) or abs(v-(col[0]-mu)/sd)<1e-10
    return dict(raw=raw[0],s=sums,ss=ss,z=z)

def mean(xs):
    a=[x for x in xs if x!=None]
    return math.fsum(a)/len(a) if a else None

def fit(train):
    return [[mean(col) for col in zip(*rows)] for rows in train]

def score(z,m):
    idx=[j for j,x in enumerate(z) if x!=None and all(row[j]!=None for row in m)]
    ds=[math.sqrt(math.fsum((z[j]-row[j])**2 for j in idx)) for row in m]
    # Dot product discriminant including the squared centroid norm.
    h=[sum(row[j]*(2*z[j]-row[j]) for j in idx) for row in m]
    w=ds[0]<min(ds[1:])
    assert w==(h[0]>max(h[1:]))
    return ds,w

def target(models):
    _,p=s.eyes()
    r=rng('outer',0)
    z=[measure(p if not i else shuffle(p,r),rng('inner',i))['z'] for i in range(200)]
    ps=[]
    hits=[]
    for m,rad in models:
        d=[score(v,m)[0] for v in z]
        hits.append(d[0][0]<=rad and d[0][0]<min(d[0][1:]))
        for j in (1,2):
            ps.append(sum(x[j]-x[0]>=d[0][j]-d[0][0] for x in d)/200)
    return dict(z=z,p=ps,hits=hits,signal=all(hits) and all(v*(4-i)<=.05 for i,v in enumerate(sorted(ps))))

def main():
    start=time.perf_counter()
    report={}
    models=[]
    for lang in s.BOOK:
        book=s.Book(lang)
        data=[]
        for i in range(96):
            r=rng(lang,i)
            info,seqs=book.draw(r)
            _,packets=s.encode(book,r,seqs)
            data.append([measure(p,rng(lang+a,i)) for a,p in zip(s.ARMS,packets)])
        m=fit([[x[j]['z'] for x in data[:64]] for j in range(3)])
        calls=[]
        for triple in data[64:]:
            calls.append([score(x['z'],m) for x in triple])
        counts=[sum(b for d,b in col) for col in zip(*calls)]
        rad=sorted(x[0][0][0] for x in calls)[30]
        passed=counts[0]>=24 and max(counts[1:])<=3
        if passed: models.append((m,rad))
        print(lang,counts,m,rad,flush=True)
        report[lang]=dict(data=data,m=m,calls=calls,counts=counts,radius=rad,passed=passed)
    if len(models)==2: report['E']=target(models)
    report['seconds']=time.perf_counter()-start
    (OUT/'primary.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    print(report['seconds'])
if __name__=='__main__': main()
