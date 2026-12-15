"""Combine certified row-subset charge deficits, with two disjoint-set checks."""
from domain import C,W,L,rng,old,packets,tape,trace,save,GEN,OUT
from blocks import subsets,Runner
from decide import valid
import numpy as np
import itertools,time,json

def total(d,l,verify):
    # d[q] is a matrix of required losses in subset q.
    # Split the subset into the part containing its lowest bit and the rest.
    full=(1<<l)-1
    best=np.zeros_like(d)
    for m in range(1,full+1):
        bit=m&-m
        t=m
        while t:
            if t&bit and t.bit_count()<=4:
                np.maximum(best[m],d[t]+best[m^t],out=best[m])
            t=(t-1)&m
    if verify:
        # Alternatively insert nonempty disjoint blocks one at a time.
        a=np.zeros_like(d)
        for t in subsets(l):
            rem=full^t
            u=rem
            while True:
                np.maximum(a[u|t],a[u]+d[t],out=a[u|t])
                if not u:break
                u=(u-1)&rem
        assert np.array_equal(a,best)
    blocks=[sum(1<<((j+k)%l) for k in range(4)) for j in range(l)]
    return np.maximum(best[-1],(sum(d[t] for t in blocks)+3)//4)

def bounds(visits,scores,l,A,n=82,verify=False):
    # Columns are case, row, number of exceptional slots in that row.
    caps=np.zeros((len(visits),l,4),dtype=np.int16)
    for h,ev in enumerate(visits):
        distinct=[set() for _ in range(n+1)]
        for x,y,t in ev:distinct[x].add(y)
        for b in range(l):
            top=sorted((len(t) for t in distinct[b::l]),reverse=True)[:3]
            caps[h,b,1:]=np.cumsum((top+[0,0,0])[:3])
    diff=252-252//(56 if n==82 else n-A+1)
    orig=np.zeros((1<<l,len(visits),1),dtype=np.int16)
    for j,m in enumerate(subsets(l)):
        orig[m,:,0]=np.maximum(0,(scores[:,j]-252*A+diff-1)//diff)
    values=[]
    for free in (False,True):
        for k in range(4):
            choose=itertools.combinations if free else itertools.combinations_with_replacement
            dist=np.array([[a.count(b) for b in range(l)] for a in choose(range(l),k)])
            reduction=[caps[:,i,dist[:,i]] if not free else 82*(dist[None,:,i]>0) for i in range(l)]
            d=np.zeros((1<<l,len(visits),len(dist)),dtype=np.int16)
            for m in subsets(l):
                credit=sum(reduction[i] for i in range(l) if m>>i&1)
                d[m]=np.maximum(0,orig[m]-credit)
            values.append(total(d,l,verify).min(axis=1))
    v=np.stack(values,axis=1)
    assert (np.diff(v[:,:4])<=0).all() and (np.diff(v[:,4:])<=0).all()
    assert (v[:,:4]>=v[:,4:]).all()
    return v.tolist()

def small():
    r=rng('joint')
    p=Runner(0)
    checks=0
    for j in range(36):
        n=5;l=4;A=1+j%4
        dr=tape(j%3);s='RF'[j%2]
        ev=[(r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(5+j%15)]
        z=p.trial(ev,dr,s,l,n,A)
        limits=bounds([ev],np.array([list(z.values())]),l,A,n,True)[0]
        for tail in itertools.product(range(n),repeat=l-1):
            w=(0,)+tail
            for b in old.partitions(n):
                if len(set(b))!=A:continue
                bad=[x for x,y,t in ev if not valid([(x,y,t)],dr,s,w,b)]
                for col,size in enumerate((n+1,l)):
                    deficits=sorted([sum(x%size==i for x in bad) for i in range(size)],reverse=True)
                    for k in range(4):
                        assert limits[4*col+k]<=sum(deficits[k:])
                        checks+=1
    p.close()
    return checks

def main():
    start=time.process_time()
    checks=small()
    eyes=[]
    source=dict(json.loads((OUT/'blocks0.json').read_text())['packets'])
    direct=json.loads((OUT/'losses.json').read_text())['rows']
    prior={tuple(z[:5]):z[-1] for z in direct}
    frames={}
    for name,ws,D in packets():
        for i,f,s in C.SETTINGS:
            frames[name,i,f,s]=trace(ws,D[L.NAMED[i][0]],f)
    for l in range(5,9):
        labels=[];visits=[];scores=[]
        for name,rows in source.items():
            for i,f,s,k,v in rows:
                if k!=l:continue
                labels.append((name,i,f,s,k))
                visits.append(frames[name,i,f,s])
                scores.append(v)
        results=[]
        for a,A in enumerate(C.A_LIST):
            out=bounds(visits,np.array(scores,dtype=np.int32),l,A,verify=True)
            assert all(v[0]==prior[q][a][0] for v,q in zip(out,labels))
            results.append(out)
        eyes.extend([*key,list(z)] for key,z in zip(labels,zip(*results)))
    print(checks,time.process_time()-start)
    save('joint',dict(fields='packet i f s L. For each A: visits left after k=0..3 slots, then k=0..3 whole rows',tiny=checks,rows=eyes,cpu=time.process_time()-start))

if __name__=='__main__':main()
