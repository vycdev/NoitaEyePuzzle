from test import *
import math

def local(line,off,q,domain,mask):
    # Return only repeated-column projections, deduplicated.
    n=len(line)
    left=max(0,-off);right=min(n,len(q)-off)
    keep=[j for j in range(left,right) if q.count(q[off+j])>1]
    pool=set()
    a=''.join(c for c in line if c in V)
    b=''.join(c for c in line if c not in V)
    count=0
    if mask:
        for ids in itertools.combinations(range(n),len(a)):
            v=set(ids)
            order=list(ids)+[j for j in range(n) if j not in v]
            for f,g in [(1,1),(1,-1),(-1,1),(-1,-1)]:
                x=['']*n
                for j,c in zip(order,a[::f]+b[::g]):x[j]=c
                ok=True
                for t in keep:
                    r=q[t+off]
                    if x[t] not in domain[r] or any(x[j]!=x[t] and q[j+off]==r for j in keep if j<t):
                        ok=False;break
                if ok:
                    count+=1
                    pool.add(tuple(x[t] for t in keep))
    else:
        hist={}
        def dfs(a,b,t):
            nonlocal count
            if t==n:
                count+=1
                pool.add(tuple(hist[q[j+off]] for j in keep));return
            for rail in range(2):
                if not (b if rail else a):continue
                c=(b if rail else a)[0]
                r=q[t+off] if t in keep else None
                if r is not None and (c not in domain[r] or hist.get(r,c)!=c):continue
                fresh=r is not None and r not in hist
                if fresh:hist[r]=c
                dfs(a if rail else a[1:],b[1:] if rail else b,t+1)
                if fresh:del hist[r]
        for x in (a,a[::-1]):
            for y in (b,b[::-1]):dfs(x,y,0)
    return [q[j+off] for j in keep],pool,count

def exact(run,s,q,mask):
    domain={r:set(''.join(run)) for r in q}
    log=[]
    while True:
        old=domain.copy()
        off=-s;groups=[]
        for i,line in enumerate(run):
            if off>=len(q):break
            if off+len(line)>0:
                labels,pool,count=local(line,off,q,domain,mask)
                log.append([i+1,4*math.comb(len(line),sum(c in V for c in line)),count,len(pool)])
                if not pool:return False,log
                for r,vals in zip(labels,zip(*pool)):
                    domain[r]=domain[r].intersection(vals)
                    if not domain[r]:return False,log
                groups.append((labels,pool))
            off+=len(line)
        if domain==old:break
    def join(j,seen):
        if j==len(groups):return True
        labels,pool=groups[j]
        for row in pool:
            if all(seen.get(r,c)==c for r,c in zip(labels,row)):
                if join(j+1,{**seen,**dict(zip(labels,row))}):return True
        return False
    return join(0,{}),log

def main():
    t=time.monotonic()
    runs=books();_,qs=base.eyes()
    records=[]
    for raw in (B/'merge.out').read_text().splitlines():
        l,r,p,_,_,_,hits,s,_=map(int,raw.split())
        if not hits:continue
        assert hits==1
        run=runs[l*50+r-1];q=qs[p]
        data=dict(lang=['EN','FI'][l],runo=r,panel=base.names[p],offset=s)
        for label,y in [('test',q),('positive',list(''.join(run)[s:s+len(q)]))]:
            a=exact(run,s,y,False);b=exact(run,s,y,True)
            assert a==b
            if label=='positive':assert a[0]
            print(label,a,flush=True)
            data[label]=a
        records.append(data)
    (O/'residual.json').write_text(json.dumps(records,indent=2)+'\n')
    print(time.monotonic()-t)
if __name__=='__main__':main()
