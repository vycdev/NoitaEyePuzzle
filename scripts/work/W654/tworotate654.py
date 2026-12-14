"""Generate ID-preserving rotations with two changes in the damaged row."""
from itertools import permutations, product
from collections import defaultdict, Counter
from functools import lru_cache
from common654 import data, cpu, allmoves, solve, save, restore
from audit654 import read
from prep654 import banks
from residual654 import reduced
from join654 import index, panel_signatures
from forward654 import advance
from continuations import canonical
import transport, sys

def rules(p,z,m,rev):
    for sites,boards,x in banks(p,m,rev):
        assert set(sites)==set(range(20))|{26}
        raw=sum(x[:z]+x[z+1:],[])
        names={}
        key=bytes(names.setdefault(t,83+len(names)) if t>=83 else t for t in raw if t is not None)
        root=bytes(names.get(t,170+t-83) if t>=83 else t for t in boards[z])
        free=[y for y in range(83) if m[y]!=82 and not any((y+i)%83 in sites.values() for i in (-1,0,1))]
        yield key,sites,root,free

def possible(p,z,m,n,rev,repeat):
    pairs=[(l,r) for l,r in product(rules(p,z,m,rev),rules(p,z,n,rev)) if l[0]==r[0]]
    def values(leg,hist,move):
        _,s,root,free=leg
        if rev: b=[root[transport.trace(move,hist,len(hist),y)] for y in range(83)]
        else:
            b=root
            for t in hist: b=advance(b,move,t==26)
        by=defaultdict(set)
        for t,y in s.items(): by[min(170,b[y])].add(t)
        for y in free: by[min(170,b[y])].add(20)
        return by
    @lru_cache(None)
    def table(a,b):
        rel=defaultdict(int)
        for idx,(left,right) in enumerate(pairs):
            A=values(left,a,m)
            B=values(right,b,n)
            for tag in A.keys()&B.keys():
                for x,y in product(A[tag],B[tag]): rel[x,y]|=1<<idx
        return sorted(rel.items())
    base=tuple(p['crib'][z][30:])
    prior=p['crib'][z][29]
    old=sorted(set(sum(p['crib'],[]))&set(range(20,26)))
    new=sorted(set(range(20,26))-set(old))
    def expand(w):
        def step(i,out,used):
            if i==6:
                if sum(t!=x for t,x in zip(out,base))==2: yield out
                return
            choices=old+new[:used+1] if w[i]==20 else [w[i]]
            for t in choices: yield from step(i+1,out+(t,),used+int(t in new and t not in out))
        yield from step(0,(),0)
    def dfs(a,b,ha,hb,cost,live):
        i=len(a)
        if i==6:
            for w in expand(a):
                v=tuple(restore(w[:j]+w[j+1:],g,w[j]))
                if v==w: continue
                if tuple(min(t,20) if t!=26 else t for t in v)!=b: continue
                if not repeat and any(t==k for r in (w,v) for t,k in zip((prior,)+r,r)): continue
                yield j,g,w,v
            return
        for (x,y),mask in table(ha,hb):
            if not mask&live: continue
            if (i<min(j,g) or i>max(j,g)) and x!=y: continue
            if not repeat and min(j,g)<=i<=max(j,g) and x==y!=20: continue
            if j<i<=g and x!=b[-1] or g<i<=j and y!=a[-1]: continue
            if i==g and j<g and y!=a[j] or i==j and g<j and x!=b[g]: continue
            c=cost+int(x!=base[i] and not (x==20 and 20<=base[i]<26))
            if c>2: continue
            yield from dfs(a+(x,),b+(y,),ha+(26 if x==26 else 0,),hb+(26 if y==26 else 0,),c,live&mask)
    for j,g in permutations(range(6),2): yield from dfs((),(),(),(),0,-1)

def check(p,z,m,n,rev,repeat):
    choices=sorted(set(possible(p,z,m,n,rev,repeat)),key=lambda a:(len(set(a[2])&set(range(20,26))),a))
    if not choices: return 0,None
    q=reduced(p,z,[])
    A=index(q,m,rev)
    B=index(q,n,rev)
    common=sorted(A.keys()&B.keys())
    left=lru_cache(32)(panel_signatures({k:A[k] for k in common},m,rev))
    right=lru_cache(32)(panel_signatures({k:B[k] for k in common},n,rev))
    for j,g,w,v in choices:
        joint=left(w)&right(v)
        if not joint: continue
        for t in range(27):
            joint-=right(w[:j]+(t,)+w[j+1:])
            if not joint: break
        if joint:
            code,vals=min(joint)
            groups=[code[i:i+6] for i in range(0,48,6)]
            groups.insert(z,vals)
            sig=canonical(b''.join(groups))
            return len(choices),[0,0,30+j,30+g,list(w),list(v),list(sig)]
    return len(choices),None

def run(pair):
    start=cpu()
    p,r=data()[pair-1]
    moves,_=allmoves(pair,r)
    pairs=read('project')['rows'][str(pair)]['pairs']
    clean=read('cross')['events']
    priority={(z,x[0],choices[0][0]) for x,z,js,choices in clean} if pair==2 else set()
    orders=sorted([(z,x,y) for z,a,b in pairs for x,y in [(a,b),(b,a)]],key=lambda e:(e not in priority,e[1]>8,e[1],e[2],e[0]))
    name='tworotate'+str(pair)+'.json'
    obj=[]
    for repeat in (False,True):
        times=Counter()
        for z,x,y in orders:
            args=p,z,moves[x-1],moves[y-1]
            try:
                a,t=solve.timed(check,*args,False,repeat,limit=30)
                b,u=solve.timed(check,*args,True,repeat,limit=30)
            except TimeoutError:
                print('UNKNOWN',pair,z,x,y,flush=True)
                save(name,dict(cpu=cpu()-start,rows=obj,cap=[repeat,z,x,y]))
                return
            assert a==b
            times[x,0]+=t
            times[x,1]+=u
            obj.append([pair,z,x,y,t,u,a[1],a[0],repeat])
            if len(obj)%10==0 or len(obj)<3 or a[1]:
                print(pair,len(obj),z,x,y,a[0],bool(a[1]),cpu()-start,flush=True)
            assert max(times.values())<30
            if a[1]:
                print(a[1],flush=True)
                save(name,dict(cpu=cpu()-start,rows=obj))
                return
        save(name,dict(cpu=cpu()-start,rows=obj))
if __name__=='__main__': run(int(sys.argv[1]))
