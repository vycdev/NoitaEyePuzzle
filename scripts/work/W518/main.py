"""W518. Run with python3 -B from the repository root."""
import hashlib, json, math, random, sys, time
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W487'))
from screen import inputs, walk, edges, ZERO, corpus, LABELS, ATLAS
OUT=Path('results/work/W518')
EPS=1e-10

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W518|{arm}|{i}'.encode()).digest(),'big'))

def score(words):
    t={}
    for w in words:
        for x,m,y in zip(w,w[1:],w[2:]):
            if m not in t:
                t[m]=[0]*8
            r=t[m]
            b=ZERO[y][1]
            r[0]+=1
            r[1]+=b
            for d,z in enumerate(ZERO[x]):
                r[2+d]+=z
                r[5+d]+=z*b
    s=[0.]*3
    v=s.copy()
    lo=s.copy()
    hi=s.copy()
    k=[0]*3
    for r in t.values():
        n,y=r[:2]
        if y in (0,n): continue
        for d in range(3):
            x,h=r[2+d],r[5+d]
            if x in (0,n): continue
            k[d]+=1
            e=x*y/n
            s[d]+=h-e
            lo[d]+=max(0,x+y-n)-e
            hi[d]+=min(x,y)-e
            v[d]+=x*(n-x)*y*(n-y)/(n*n*(n-1))
    return [dict(r=a,v=b,z=a/math.sqrt(b) if b else 0.,low=l,high=h,informative=i)
            for a,b,l,h,i in zip(s,v,lo,hi,k)]

def select(tr,te):
    z=[abs(r['z']) for r in tr]
    d=next(i for i,x in enumerate(z) if x>=max(z)-EPS)
    sign=1 if tr[d]['z']>=-EPS else -1
    return d,sign,sign*te[d]['z']

def evaluate(runs,detail=False):
    tr=score(w for j,a,w in runs if j<6)
    te=score(w for j,a,w in runs if j>=6)
    d,s,t=select(tr,te)
    if not detail: return t
    panels=[score(w for j,a,w in runs if j==p) for p in range(6,9)]
    return dict(train=tr,test=te,panels=panels,d=d,sign=s,t=t,
                good=sum(s*r[d]['r']>EPS for r in panels))

def euler(runs,R,d=None):
    out=[]
    for j,a,w in runs:
        if d is None: u=walk(w,R)
        else:
            def agreement(v):
                return sum(ZERO[x][d]==ZERO[y][1] for x,y in zip(v,v[2:]))
            u=max((walk(w,R) for _ in range(256)),key=agreement)
        assert edges(u)==edges(w) and (u[0],u[-1])==(w[0],w[-1])
        out.append((j,a,u))
    return out

def shuffle(runs,R,base,counts):
    out=[]
    for j,b in enumerate(base):
        spans=[(a,len(w)) for p,a,w in runs if j==p]
        cells=[i for a,n in spans for i in range(a,a+n)]
        vals=[b[i] for i in cells]
        while True:
            counts[j]+=1
            R.shuffle(vals)
            u=b.copy()
            for i,v in zip(cells,vals): u[i]=v
            if all(x!=y for x,y in zip(u,u[1:])): break
        out.extend((j,a,tuple(u[a:a+n])) for a,n in spans)
    return out

def tail(T,t):
    T.sort()
    n=sum(v>=t-EPS for v in T)
    return dict(ge=n,p=(n+1)/1000,ties=sum(abs(v-t)<=EPS for v in T),
                q=[T[i] for i in (0,499,949,974,998)])

def test(runs,base,arm,i):
    ans=evaluate(runs,True)
    R=rng(arm+'-N',i)
    counts=[0]*9
    N=tail([evaluate(shuffle(runs,R,base,counts)) for _ in range(999)],ans['t'])
    R=rng(arm+'-E',i)
    E=tail([evaluate(euler(runs,R)) for _ in range(999)],ans['t'])
    l,h=sorted([N['p'],E['p']])
    ans.update(N=N,E=E,attempts=counts,passed=l<=.025 and h<=.05 and ans['good']>=2)
    if arm=='positive':
        d=i%3
        real=all(ans[k][d]['r']>EPS for k in ('train','test'))
        ans.update(real=real,recovered=d==ans['d'],detected=ans['passed'] and real and d==ans['d'])
    print(arm,i,ans['d'],ans['sign'],ans['t'],ans['good'],N['p'],E['p'],ans['passed'],flush=True)
    return ans

def bodies():
    data=corpus.load()
    return [data[name]['values'][1:] for name in corpus.NAMES]

if __name__=='__main__':
    start=time.monotonic()
    _,runs=inputs()
    base=bodies()
    assert list(map(len,base))==[98,102,117,101,136,123,118,119,113]
    for arm in sys.argv[1:]:
        t=time.monotonic()
        rows=[]
        for i in (['eye'] if arm=='eye' else range(24)):
            packet=runs if arm=='eye' else euler(runs,rng(arm,i),i%3 if arm=='positive' else None)
            rows.append(test(packet,base,arm,i))
        (OUT/(arm+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-t,rows=rows))+'\n')
