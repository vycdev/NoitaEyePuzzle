"""From repo root: python3 -B scripts/work/W616/screen.py"""
import sys, random, hashlib, json, time, itertools, math
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0,'scripts/work/W583')
import inputs as base
from lag4_isomorph_precision import EulerSampler
out=Path('results/work/W616')
names=base.names
I=range(9)
pairs=[(i,j) for i in I for j in I if (i+j)%2]
T=[[k for a,b in runs for k in range(a,b-2)] for runs in base.runs]
E=base.starts
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W616|{arm}|{i}'.encode()).digest(),'big'))

def save(file,record):
    (out/(file+'.json')).write_text(json.dumps(record,sort_keys=True)+'\n')

def words(p):
    return [{(v[k],v[k+1],v[k+2]) for k in T[i] if v[k]!=v[k+2]} for i,v in enumerate(p)]

def hits(p):
    # Of the Cartesian product of occurrences, only consecutive joins overlap.
    edges=[Counter((v[k],v[k+1]) for k in E[i]) for i,v in enumerate(p)]
    tri=[Counter((v[k],v[k+1],v[k+2]) for k in T[i]) for i,v in enumerate(p)]
    h=set()
    for i,j in pairs:
        e=edges[j]
        for x,y,z in tri[i]:
            if x==z: continue
            for sign,a,c in [(1,z,x),(-1,x,z)]:
                if e.get((a,y),0)*e.get((y,c),0)>tri[j].get((a,y,c),0):
                    h.add((i,j,x,y,z,sign))
    return h

def replay(p):
    # Walk targets first, indexing successors, then look up whole source words.
    sets=[]
    for i,v in enumerate(p):
        free=set(base.free[i])
        sets.append({tuple(v[t:t+3]) for t in free if {t+1,t+2}<=free and len(set(v[t:t+3]))==3})
    w={}
    for j,v in enumerate(p):
        after=defaultdict(list)
        for l,r in base.runs[j]:
            for t in range(l,r-1): after[v[t]].append(t)
        for a,locations in after.items():
            for t in locations:
                b=v[t+1]
                for u in after.get(b,()):
                    c=v[u+1]
                    if abs(t-u)<2 or c==a: continue
                    for i in range(1-j%2,9,2):
                        if (a,b,c) in sets[i]:w[i,j,a,b,c,-1]=(t,u)
                        if (c,b,a) in sets[i]:w[i,j,c,b,a,1]=(t,u)
    return w

def check(p):
    h=hits(p)
    assert h==replay(p).keys()
    return h

def score(h):
    return sum(k[-1] for k in h)

def stats(h):
    return [score(h),sum(k[-1]>0 for k in h),sum(k[-1]<0 for k in h)]+[
        score(k for k in h if k[0]//2!=m and k[1]//2!=m) for m in range(5)]

def summary(x,y):
    return dict(observed=x,ge=sum(v>=x for v in y),p=(1+sum(v>=x for v in y))/(1+len(y)),
                mean=sum(y)/len(y),hist=dict(Counter(y)))

def plant(p,r,n=8,sign=1,first_pair=None,joined=False):
    q=[v[:] for v in p]
    locked=[set() for i in I]
    placements=[]
    for attempt in range(1,10001):
        avail=[[k for k in base.free[i] if k not in locked[i]] for i in I]
        h=[Counter(v[t] for t in a) for v,a in zip(q,avail)]
        i,j=first_pair if first_pair and not placements else r.choice(pairs)
        common=sorted(h[i].keys() & h[j].keys())
        centers=[b for b in common if h[j][b]>=2]
        if len(common)<3 or not centers: continue
        b=r.choice(centers)
        a,c=r.sample([x for x in common if x!=b],2)
        key=(i,j,a,b,c,sign)
        if key in placements:continue
        src=[t for t in T[i] if locked[i].isdisjoint(range(t,t+3))]
        dst=[t for t in E[j] if locked[j].isdisjoint([t,t+1])]
        if not src or len(dst)<2:continue
        t=r.choice(src)
        u,v=r.sample(dst,2)
        if abs(u-v)<2:continue
        d,e=(c,a) if sign==1 else (a,c)
        specs={i:{t:a,t+1:b,t+2:c},j:{u:d,u+1:b,v:b,v+1:e}}
        if joined:
            assert n==1 and sign==1
            u=r.choice(T[j])
            specs[j]={u:c,u+1:b,u+2:a}
        trial=q[:]
        for m,D in specs.items():
            w=trial[m]=q[m][:]
            pool=avail[m][:]
            for k,x in D.items():
                donor=r.choice([l for l in pool if w[l]==x])
                w[k],w[donor]=w[donor],w[k]
                pool.remove(k)
            if not base.clean(w): break
        else:
            q=trial
            for m,D in specs.items():locked[m].update(D)
            placements.append(key)
            if len(placements)==n:
                assert sum(map(len,locked))==7*n-int(joined) and base.hist(q)==base.hist(p)
                if joined:
                    assert (a,b,c) in words(q)[i] and (c,b,a) in words(q)[j]
                else: assert set(placements)<=check(q)
                return q,placements,attempt
    raise RuntimeError('plant cap')

def calibration(p):
    records=[]
    for arm in ['positive','negative']:
        for i in range(24):
            q=base.shuffle(p,rng(arm,i))
            before=score(check(q))
            pl=[]; attempts=0
            if arm=='positive': q,pl,attempts=plant(q,rng('place',i))
            s=score(check(q))
            refs=[score(check(base.shuffle(q,rng(f'{arm}-ref-{i}',k)))) for k in range(199)]
            records.append(dict(arm=arm,i=i,before=before,pl=pl,attempts=attempts,**summary(s,refs)))
        print(arm,sum(x['p']<=.05 for x in records if x['arm']==arm),flush=True)
    save('calibration',records)

def tiny():
    results=[]
    for i,x in enumerate(['01020304','0102030','01020103','0120210','010212031']):
        seq=list(map(int,x))
        s=EulerSampler(seq)
        support={(seq[0],*z,seq[-1]) for z in itertools.permutations(seq[1:-1])
                 if Counter(zip((seq[0],*z),(*z,seq[-1])))==s.bigrams}
        r=rng('tiny',i)
        counts=Counter(tuple(s.draw(r)) for _ in range(20000))
        assert counts.keys()==support
        mu=20000/len(counts)
        z=max(abs(n-mu) for n in counts.values())/math.sqrt(mu*(1-1/len(counts)))
        assert z<6
        results.append(dict(seq=x,z=z,counts={''.join(map(str,k)):n for k,n in counts.items()}))
    save('tiny',results)

def screen(p):
    H=check(p)
    W=words(p)
    loc=replay(p)
    witnesses=[dict(key=k,target=loc[k],source=[t for t in T[k[0]] if tuple(p[k[0]][t:t+3])==k[2:5]]) for k in sorted(H)]
    sam=[(i,a,b,EulerSampler(v[a:b])) for i,v in enumerate(p) for a,b in base.runs[i]]
    mob=Counter()
    lost=Counter()
    counts=Counter()
    packets=set()
    rows={}
    for arm in ['M','Euler']:
        ref=[]
        for k in range(999):
            r=rng(arm,k)
            if arm=='M': q=base.shuffle(p,r)
            else:
                q=[v[:] for v in p]
                for i,a,b,s in sam:q[i][a:b]=s.draw(r)
                packets.add(tuple(map(tuple,q)))
                for i,w in enumerate(words(q)):
                    lost.update((i,*x) for x in W[i]-w)
                    for n,A in [(1,base.free),(3,T)]:
                        mob.update((n,i,t) for t in A[i] if q[i][t:t+n]!=p[i][t:t+n])
            h=check(q)
            if arm=='Euler':counts.update(h)
            ref.append(stats(h))
        rows[arm]=[summary(x,y) for x,y in zip(stats(H),zip(*ref))]
        print(arm,rows[arm][0])
    mobility=[]
    for i in I:
        def fmt(nums):
            return [len(nums),sum(x>0 for x in nums),sum(nums)/999]
        mobility.append([names[i],fmt([mob[1,i,t] for t in base.free[i]]),
                         fmt([mob[3,i,t] for t in T[i]]),fmt([lost[(i,*x)] for x in W[i]])])
    save('screen',dict(witnesses=witnesses,rows=rows,mobility=mobility,runs=base.runs,
                       packets=len(packets),counts=[(k,counts[k]) for k in sorted(H|counts.keys())]))

if __name__=='__main__':
    start=time.monotonic()
    tiny()
    p=base.load()
    calibration(p)
    screen(p)
    print(time.monotonic()-start)
