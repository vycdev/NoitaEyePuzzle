"""Line-only, equality-only and common-position screens."""
from source import *
from scan import local,windows,join
from replay import merge
from functools import lru_cache

def common(a,b):
    if ''.join(a)==''.join(b):return [(i,i) for i in range(len(''.join(a)))]
    m,=[i for i in range(len(a)) if a[i]!=b[i]]
    k=len(''.join(a[:m]))
    n=len(''.join(a[m+1:]))
    return [(i,i) for i in range(k)]+[(k+len(a[m])+j,k+len(b[m])+j) for j in range(n)]

def implication(t,w):
    return all(w[j]==w[i] for j,i in enumerate(code(t)))

def indexed(a,b,edges,x):
    u,v=map(list,zip(*edges))
    z=''.join(a[i] for i in u)
    H=defaultdict(Counter)
    for p,r in enumerate(x):
        for s in range(len(r)-len(a)+1):
            values=bytes(r[s+i] for i in u)
            H[values][p,s>=23]+=1
    counts=[0]*4
    for q,r in enumerate(x):
        for s in range(len(r)-len(b)+1):
            values=bytes(r[s+i] for i in v)
            for (p,late),n in H.get(values,{}).items():
                if p==q:continue
                counts[0]+=n
                counts[1]+=n*(late and s>=23)
                if implication(z,values):
                    counts[2]+=n
                    counts[3]+=n*(late and s>=23)
    return counts

def direct(a,b,edges,x):
    i,j=edges[0]
    by=defaultdict(list)
    for q,row in enumerate(x):
        for t in range(len(row)-len(b)+1):
            by[row[t+j]].append((q,t))
    h=[0]*4
    for p,row in enumerate(x):
        for s in range(len(row)-len(a)+1):
            for q,t in by[row[s+i]]:
                if p==q:continue
                for m,n in edges:
                    if row[s+m]!=x[q][t+n]:break
                else:
                    late=min(s,t)>=23
                    h[0]+=1;h[1]+=late
                    if all(row[s+k]==row[s+l] for k,_ in edges for l,_ in edges if a[k]==a[l]):
                        h[2]+=1;h[3]+=late
    return h

def trials(a,x):
    ref=code(a)
    out=[]
    for p,r in enumerate(x):
        for s in range(len(r)-len(a)+1):
            if all(r[s+i]==r[s+j] for i,j in enumerate(ref)):
                out.append((p,s))
    return out

def run():
    t0=time.perf_counter()
    arms,lines,_,_=roster()
    seq={i:v[0] for i,v in encode(lines).items()}
    x=physical()[0];win=windows(x)
    @lru_cache(None)
    def loc(a):
        s,m=local(a,win)
        d=trials(a,x)
        assert [v for v in d if len(set(x[v[0]][v[1]:v[1]+len(a)]))==len(set(a))]==m
        return s,m,d
    @lru_cache(None)
    def cross(a,b,e):
        h=indexed(a,b,e,x)
        assert direct(a,b,e,x)==h
        return h
    out={}
    for arm,ps in arms.items():
        h=Counter();subset=[];examples=[]
        for i,j in ps:
            a,b=seq[i],seq[j]
            es=common(lines[i][0],lines[j][0])
            e=tuple((u,v) for u,v in es if a[u]==b[v])
            assert len(es)>=12 and len(e)>=1
            h['flag_changes']+=len(e)!=len(es)
            h['menu']+=sum((len(r)+1-len(a))*(len(t)+1-len(b)) for p,r in enumerate(x) for q,t in enumerate(x) if p!=q)
            _,l,g=loc(a);_,r,k=loc(b)
            hits=join(a,b,x,l,r)
            assert hits==[(p,s,q,t) for p,s in l for q,t in r if p!=q and merge(a,x[p][s:s+len(a)],b,x[q][t:t+len(b)])]
            h['C']+=len(hits)
            for p,s in g:
                for q,t in k:
                    if p!=q:
                        h['relaxed_local_product']+=1
                        left=x[p][s:s+len(a)];right=x[q][t:t+len(b)]
                        z=implication(a+b,left+right)
                        assert z==all(left[u]==right[v] for u,c in enumerate(a) for v,d in enumerate(b) if c==d)
                        h['relaxed_joint']+=z
            y=cross(a,b,e)
            if any(y):subset.append([i,j,len(e),*y])
            for tag,v in zip(('shared','late','plus','plusLate'),y):h[tag]+=v
            if len(examples)<24:
                keys=sorted(set(a+b))
                d=dict(zip(keys,range(len(keys))))
                u,v=bytes(map(d.get,a)),bytes(map(d.get,b))
                assert direct(a,b,e,[u,v])==indexed(a,b,e,[u,v]) and indexed(a,b,e,[u,v])[2]>=1
                bad=bytearray(v);bad[e[0][1]]=82
                assert direct(a,b,e,[u,bad])==indexed(a,b,e,[u,bad])
                assert indexed(a,b,e,[u,bad])[0]==0
                examples.append([i,j])
        sides=[]
        for side in range(2):
            ids=sorted({p[side] for p in ps})
            sides.append(dict(ids=len(ids),C=sum(len(loc(seq[i])[1]) for i in ids),
                loose=sum(len(loc(seq[i])[2]) for i in ids),best=max(loc(seq[i])[0]['best'] for i in ids),
                starts=sum(sum(loc(seq[i])[0]['hist'].values()) for i in ids)))
        print(arm,h,sides,len(subset))
        out[arm]=dict(counts=h,sides=sides,nonzero=subset,tests=examples)
    out['seconds']=time.perf_counter()-t0
    save('anchor',out)
if __name__=='__main__':run()
