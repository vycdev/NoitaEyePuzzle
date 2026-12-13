from inputs import *
from itertools import permutations, product
from time import perf_counter
from bisect import bisect_left

orders=list(permutations(range(4)))
independent=[x for x in product(range(4),repeat=4) if len(set(x))==4]
assert independent==orders

def join(a,b):
    # Merge two sorted streams of unique tuple keys
    i=j=n=0
    while i<len(a) and j<len(b):
        if a[i]==b[j]:n+=1;i+=1;j+=1
        elif a[i]<b[j]:i+=1
        else:j+=1
    return n

def audit(p):
    seq=[]
    for v,rs in zip(p,runs):
        edges=sorted((x,y) for l,h in rs for x,y in zip(v[l:h-1],v[l+1:h]))
        seq.append([x for k,x in enumerate(edges) if not k or edges[k-1]!=x])
    rev=[sorted((y,x) for x,y in w) for w in seq[1::2]]
    return [(join(e,r),join(e,w)) for e in seq[::2] for r,w in zip(rev,seq[1::2])]

def details(p):
    edges=[{83*v[i]+v[i+1] for i in ix} for v,ix in zip(p,starts)]
    reverse=[{(x%83)*83+x//83 for x in w} for w in edges[1::2]]
    cells=[(len(e&r),len(e&w)) for e in edges[::2] for r,w in zip(reverse,edges[1::2])]
    assert cells==audit(p)
    d=[r-f for r,f in cells]
    scores=[sum(d[4*j+k] for j,k in enumerate(t)) for t in orders]
    assert scores==[d[a]+d[b+4]+d[c+8]+d[h+12] for a,b,c,h in independent]
    return cells,scores

def verify(p,q):
    assert hist(p)==hist(q)
    for a,b,ix in zip(p,q,free):
        assert len(a)==len(b) and clean(b)
        assert all(i in ix or x==y for i,(x,y) in enumerate(zip(a,b)))

def step(v,t,u,w):
    z=v.copy()
    z[t],z[u]=z[u],z[t]
    if w==t:w=u
    z[t+1],z[w]=z[w],z[t+1]
    return z

def plant(p,j,r,goal):
    types=eligible(p,j)
    best=[]
    answer=p[j+1]
    for attempt in range(100):
        v=p[j+1]
        left=types.copy()
        locked=set()
        log=[]
        while left and len(log)<goal:
            r.shuffle(left)
            ix=[i for i in starts[j+1] if i not in locked and i+1 not in locked]
            if not ix:break
            for a,b in left:
                donor=lambda x:[i for i in free[j+1] if i not in locked and v[i]==x]
                choices=list(product(ix,donor(b),donor(a)))
                r.shuffle(choices)
                for t,u,w in choices:
                    z=step(v,t,u,w)
                    if clean(z):break
                else:continue
                assert z[t:t+2]==[b,a]
                v=z
                log.append([a,b,t,u,w])
                locked.update([t,t+1])
                left.remove((a,b))
                break
            else:break
        if len(log)>len(best):
            best=log
            answer=v
        if len(best)==goal:break
    z=p[j+1].copy()
    locked=set()
    assert len(set((a,b) for a,b,*_ in best))==len(best)
    for a,b,t,u,w in best:
        assert (a,b) in types and (z[u],z[w])==(b,a)
        assert {t,t+1,u,w}<=set(free[j+1])-locked
        # replay by following original donor indices
        idx=list(range(len(z)))
        for k,pos in enumerate((u,w),t):
            l=idx.index(pos)
            idx[k],idx[l]=idx[l],idx[k]
        z=[z[i] for i in idx]
        assert clean(z)
        locked.update([t,t+1])
    assert z==answer and all(z[t:t+2]==[b,a] for a,b,t,*_ in best)
    return z,dict(attempts=attempt+1,placed=len(best),eligible=len(types),moves=best)

def grade(p,arm,n):
    cells,s=details(p)
    d=s[0]
    null=[]
    for i in range(n):
        q=shuffle(p,rng(arm,i))
        verify(p,q)
        null.append(details(q)[1])
    rank=sum(x>=d for x in s)
    tail=1+sum(x[0]>=d for x in null)
    return dict(cells=cells,scores=s,rank=rank,tail=tail,den=n+1,
                maximum_tail=1+sum(max(x)>=d for x in null),
                null_diag=sorted(Counter(x[0] for x in null).items()),
                null_best=sum(x[0]>max(x[1:]) for x in null),
                hit=d>0 and rank==1 and 20*tail<=n+1)

def run():
    t=perf_counter()
    p=load()
    result={}
    for arm in ['neg','pos']:
        rows=[]
        for i in range(24):
            q=shuffle(p,rng('neg' if arm=='neg' else 'base',i))
            moves=[]
            if arm=='pos':
                r=rng('edit',i)
                for j,goal in zip(range(0,8,2),[4,12,12,2]):
                    q[j+1],log=plant(q,j,r,goal)
                    moves.append(log)
            verify(p,q)
            rows.append(dict(grade(q,f'{arm}ref-{i}',199),moves=moves))
        result[arm]=rows
        print(arm,sum(x['hit'] for x in rows),perf_counter()-t,flush=True)
    result['eye']=grade(p,'eye',999)
    result['seconds']=perf_counter()-t
    print(result['eye'],result['seconds'])
    (out/'screen.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__':run()
