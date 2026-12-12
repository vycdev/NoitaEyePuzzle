"""W487 conditional predictions, uniform trails, and support-matched controls."""
import csv, hashlib, json, math, random, sys, time
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import corpus
OUT=Path('results/work/W487')
ATLAS=Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
LABELS='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
DIG=[(x//25,x//5%5,x%5) for x in range(125)]
ZERO=[tuple(int(d==0) for d in ds) for ds in DIG]

def rng(arm,i):
    return random.Random(int(hashlib.sha256(f'W487|{arm}|{i}'.encode()).hexdigest(),16))

def inputs():
    data=corpus.load()
    rows=list(csv.reader(open('data/derived/trigrams.csv')))[1:]
    bodies=[]
    masks={k:set() for k in LABELS}
    atlas=json.loads(ATLAS.read_text())
    assert len(atlas['rows'])==18
    for row in atlas['rows']:
        for k,(a,b) in zip(row['bodies'],row['coordinates']):
            masks[k].update(range(a,b))
    runs=[]
    for j,k in enumerate(LABELS):
        msg=data[corpus.NAMES[j]]
        tri=corpus.triangles(msg['rows'])
        assert tri==msg['trigrams']
        for t in tri:
            name,i,r,s,d,v=rows.pop(0)
            assert (name,int(i),int(r),s,tuple(map(int,d)),int(v))==(
                corpus.NAMES[j],t['index'],t['row_pair'],t['type'],tuple(t['digits']),t['value'])
        assert [t['value'] for t in tri]==msg['values']
        b=msg['values'][1:]
        assert b[0]==66 and len(masks[k])==atlas['overlap']['unique_endpoint_coverage'][k]
        bodies.append(b)
        start=24
        for end in sorted(masks[k].difference(range(24)))+[len(b)]:
            if end>start:
                runs.append((j,start,tuple(b[start:end])))
            start=end+1
    chart=sorted(set(sum(bodies,[])))
    assert not rows and len(chart)==83 and sum(map(len,bodies))==1027
    return chart,runs

def edges(w):
    return Counter(zip(w,w[1:]))

def walk(w,R):
    # Wilson with outbound edges, rooted at final glyph. For every other
    # vertex reserve the tree edge for last. Parallel arcs have separate slots.
    if len(w)<3 or len(set(w[:-1]))==len(w)-1:
        return w
    out=defaultdict(list)
    for x,y in zip(w,w[1:]):
        out[x].append(y)
    tree={w[-1]}
    last={}
    for x in out:
        y=x
        while y not in tree:
            last[y]=R.choice(out[y])
            y=last[y]
        y=x
        while y not in tree:
            tree.add(y)
            y=last[y]
    for x,L in out.items():
        if x in last:
            L.remove(last[x])
        R.shuffle(L)
        if x in last:
            L.insert(0,last[x])
    a=[w[0]]
    for _ in range(len(w)-1):
        a.append(out[a[-1]].pop())
    assert a[-1]==w[-1] and not any(out.values())
    return tuple(a)

def groups(runs):
    # Exact numeric middle value is a one-to-one key for its sorted rank.
    g=defaultdict(lambda:[[],[],[]])
    for j,_,w in runs:
        for x,m,y in zip(w,w[1:],w[2:]):
            p,t,h=g[m]
            if j<6:
                p.append(x)
            else:
                h.append((j-6,DIG[y][1]))
            t.append((x,DIG[y][1],j))
    ans=[]
    for m in sorted(g):
        p,t,h=g[m]
        a=[y for _,y,j in t if j<6]
        b=[x for x,_,j in t if j>=6]
        counts=[a.count(y)+1 for y in range(5)]
        ans.append((p,b,a,h,counts,len(a)+5))
    return ans

def score(G,R=None):
    S=[[0.,0.,0.] for _ in range(3)]
    for p,b,a,h,n,N in G:
        if R:
            R.shuffle(p)
            R.shuffle(b)
        if not a or not h:
            continue
        for d in range(3):
            c=[0]*5
            for x,y in zip(p,a):
                c[y]+=ZERO[x][d]
            k=sum(c)
            for x,(j,y) in zip(b,h):
                t,u=(c[y],k) if ZERO[x][d] else (n[y]-1-c[y],N-5-k)
                S[d][j]+=math.log((t*N+5*n[y])/((u+5)*n[y]))
    return S

def replay(runs):
    result=[]
    for div in [25,5,1]:
        train=Counter()
        test=Counter()
        for j,_,w in runs:
            for i in range(1,len(w)-1):
                m,z,y=w[i],w[i-1]//div%5==0,w[i+1]//5%5
                if j<6:
                    train[m,z,y]+=1
                    train[m,z,None]+=1
                    train[m,None,y]+=1
                    train[m,None,None]+=1
                else:
                    test[j,m,z,y]+=1
        s=[0.]*3
        for (j,m,z,y),v in test.items():
            p=(train[m,None,y]+1)/(train[m,None,None]+5)
            q=(train[m,z,y]+5*p)/(train[m,z,None]+5)
            s[j-6]+=v*(math.log(q)-math.log(p))
        result.append(s)
    return result

def verify(S,T):
    assert max(abs(x-y) for a,b in zip(S,T) for x,y in zip(a,b))<1e-10

def maximum(S):
    return max(map(sum,S))

def tail(values,V):
    values=sorted(values)
    k=sum(t>=V-1e-10 for t in values)
    return dict(n=len(values),ge=k,p=(1+k)/(1+len(values)),
                quantiles=[values[int(q*(len(values)-1))] for q in (0,.5,.95,.975,1)])

def screen(runs,i,arm='main'):
    G=groups(runs)
    S=score(G)
    verify(S,replay(runs))
    d=max(range(3),key=lambda j:sum(S[j]))
    V=sum(S[d])
    R=rng(arm+'-shuffle',i)
    P=tail([maximum(score(G,R)) for _ in range(1999)],V)
    R=rng(arm+'-trail',i)
    sample=[]
    for k in range(999):
        rr=[(j,a,walk(w,R)) for j,a,w in runs]
        T=score(groups(rr))
        if k<3:
            verify(T,replay(rr))
            assert all(edges(w)==edges(v) for (_,_,w),(_,_,v) in zip(runs,rr))
        sample.append(maximum(T))
    E=tail(sample,V)
    l,h=sorted([P['p'],E['p']])
    return dict(gains=S,total=V,winner=d,shuffle=P,trail=E,
                passed=min(S[d])>0 and l<=.025 and h<=.05)

def association(runs,d,target):
    groups=defaultdict(list)
    for j,_,w in runs:
        for x,m,y in zip(w,w[1:],w[2:]):
            groups[j>=6,m].append((ZERO[x][d],int(DIG[y][1]==target[m])))
    results=[]
    for side in [0,1]:
        v=0.
        agree=n=0
        for (s,m),pairs in groups.items():
            if s!=side:
                continue
            z,t=zip(*pairs)
            agree+=sum(a==b for a,b in pairs)
            n+=len(z)
            v+=sum(a*b for a,b in pairs)-sum(z)*sum(t)/len(z)
        results.append([agree,n,v])
    return results

def plant(chart,runs,i):
    R=rng('plant',i)
    d=i%3
    target={x:R.randrange(5) for x in chart}
    def objective(w):
        return sum(ZERO[x][d]==(DIG[y][1]==target[m]) for x,m,y in zip(w,w[1:],w[2:]))
    rr=[]
    for j,a,w in runs:
        best=max((walk(w,R) for _ in range(256)),key=objective)
        assert edges(w)==edges(best) and (w[0],w[-1])==(best[0],best[-1])
        rr.append((j,a,best))
    return rr,target

def evaluate(rr,target,i,arm):
    s=screen(rr,i,arm)
    assoc=association(rr,i%3,target)
    realized=all(v>1e-10 for _,_,v in assoc)
    s.update(case=i,association=assoc,realized=realized,
             detected=realized and s['passed'] and s['winner']==i%3)
    print(i,s['winner'],s['total'],s['shuffle']['p'],s['trail']['p'],s['detected'],flush=True)
    return s

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    eye=screen(runs,'eye')
    print(eye,flush=True)
    plants=[]
    for i in range(24):
        rr,target=plant(chart,runs,i)
        s=evaluate(rr,target,i,'main')
        s['original']=association(runs,i%3,target)
        plants.append(s)
    res=dict(runs=[[j,a,len(w)] for j,a,w in runs],eye=eye,plants=plants,seconds=time.monotonic()-start)
    (OUT/'primary.json').write_text(json.dumps(res,indent=2)+'\n')
