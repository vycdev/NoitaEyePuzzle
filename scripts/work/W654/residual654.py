"""Necessary site matches with entire preparation panels omitted."""
from collections import Counter, defaultdict
from itertools import product
from common654 import data, cpu, solve, save, restore
from cached654 import prepared
from join654 import index
from forward654 import advance
from audit654 import read
import transport

def reduced(p,z,masked):
    order=[z]+[i for i in range(9) if i!=z]
    text=[p['crib'][i][:30 if i in masked else 36] for i in order]
    return dict(crib=text,glyphs=[p['glyphs'][i] for i in order])

def schedules(m,rev):
    cache={}
    def table(root,w):
        k=tuple(26 if t==26 else 0 for t in w)
        if (root,k) not in cache:
            bs=[]
            b=root
            for j,t in enumerate(k):
                if rev:
                    bs.append(bytes(root[transport.trace(m,k,j,x)] for x in range(83)))
                else:
                    bs.append(b)
                    b=bytes(advance(b,m,t==26))
            cache[root,k]=bs
        return cache[root,k]
    return table

def pooled(item,missing):
    a={}
    def f(t): return a.setdefault(t,missing[len(a)]) if t in missing and t not in a else a.get(t,t)
    z,k,j,g,t=item
    return z,f(k),j,g,f(t)

def possible(p,r,x,z,masked,rev,changes):
    m,n=r['offers'][x-1],r['offers'][2-x]
    q=reduced(p,z,masked)
    u=q['crib'][0][30:]
    unseen=sorted(set(range(27))-set(sum(p['crib'],[])))
    if changes is None:
        # Keep all prefix rows. Omit the other edited panel's entire tail.
        opts=prepared(q,r,rev,x,prep=(0,30,u[0]),panel=0)
        options={pooled(item,unseen) for item in opts}
    else: options={(30,u[0],j,g,t) for j,g,t in changes}
    A=index(q,m,rev)
    B=index(q,n,rev)
    common=sorted(A.keys()&B.keys())
    states=[(a,b) for k in common for a,b in product(A[k],B[k])]
    ta=schedules(m,rev)
    tb=schedules(n,rev)
    # Check every column for some compatible site assignment. Initially
    # relax consistency of a free choice across occurrences and adjacency
    # between different new IDs. Then require exact equality patterns.
    group=defaultdict(list)
    for a,b in states:
        group[a[2],b[2]].append((a,b))
    bytoken={}
    def tags(state,d,t):
        s,free,_=state
        if t in s: return 1<<min(170,d[s[t]])
        k=free,d
        if k not in bytoken:
            tag=0
            for y in free: tag|=1<<min(170,d[y])
            bytoken[k]=tag
        return bytoken[k]
    passed=[]
    for f,k,j,g,t in sorted(options):
        a=u[:]
        a[f-30]=k
        short=a[:j-30]+a[j-29:]
        b=restore(short,g-30,t)
        if sum(y!=v for y,v in zip(a,b))<2: continue
        def feasible():
            for (root1,root2),pairs in group.items():
                reads=list(zip(a,b,ta(root1,a),tb(root2,b)))
                for l,h in pairs:
                    if all(tags(l,d,v)&tags(h,e,w) for v,w,d,e in reads): return True
            return False
        if feasible(): passed.append((f,k,j,g,t))
    return dict(templates=len(options),states=len(states),passes=passed)

def run():
    start=cpu()
    grids=data()
    obj=[]
    for pair in (7,9):
        before=read('two')['rows'][str(pair)]
        p,r=grids[pair-1]
        cases=[(x,z,(i,),None) for x,y,z,i in before['same']]
        others=defaultdict(list)
        for x,y,z,i,l,j,g,t in before['away']: others[x,z,(i,l)].append((j,g,t))
        cases.extend((*k,vals) for k,vals in others.items())
        times=Counter()
        for x,z,masked,changes in cases:
            a,t=solve.timed(possible,p,r,x,z,masked,False,changes,limit=30)
            b,u=solve.timed(possible,p,r,x,z,masked,True,changes,limit=30)
            assert a==b
            times[x,0]+=t
            times[x,1]+=u
            obj.append(dict(pair=pair,x=x,panel=z,masked=masked,cpu=[t,u],**a))
            print(pair,x,z,masked,a['templates'],a['states'],len(a['passes']),t,u,flush=True)
            save('residual.json',dict(cpu=cpu()-start,rows=obj))
        print(times,flush=True)
        assert max(times.values())<30
if __name__=='__main__': run()
