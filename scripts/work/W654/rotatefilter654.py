"""One preparation, same missing ID. Necessary projected rotations."""
from collections import defaultdict, Counter
from itertools import permutations, combinations, product
from common654 import data, cpu, allmoves, solve, save
from prep654 import banks, variants
from filter654 import agree, emit
from continuations import canonical
from audit654 import read
from cached654 import precompute, clockmask

def rotations(row):
    for j,g in permutations(range(6),2):
        a=row[:j]+row[j+1:]
        v=a[:g]+[row[j]]+a[g:]
        if v!=row: yield 30+j,30+g,v

def reduced(word):
    return canonical([t for t in word if t is not None])

def avoid(mask,panels):
    return [t for i,u in enumerate(panels) if i not in mask for t in u]

def index(arms,rev):
    pairs=defaultdict(list)
    for a,items in arms.items():
        for z,(_,_,v) in enumerate(items):
            for mask in combinations(range(9),2):
                k=avoid(mask,v)
                if rev:
                    labels=bytes(170 if x is None else min(x,83) for x in k)
                    seen={}
                    equal=[]
                    for i,t in enumerate(k):
                        if t is None or t<83: continue
                        if t in seen: equal.append((seen[t],i))
                        seen[t]=i
                    tag=labels,tuple(equal)
                else: tag=reduced(k)
                pairs[mask,tag].append((a,z))
    targets=defaultdict(list)
    for (mask,tag),items in pairs.items():
        if len(items)<2: continue
        for (x,a),(y,b) in permutations(items,2):
            if x!=y: targets[y].append((b,x,a,mask))
    return targets

def different(p,m,y,groups,items,rev):
    out=set()
    for b,x,a,mask in items:
        s,d,u=groups[x][a]
        t,e,v=groups[y][b]
        l,r=avoid(mask,u),avoid(mask,v)
        for z,i in permutations(mask):
            for j,g,w in rotations(p['crib'][z][30:]):
                h=emit(e[z],t,m,w,rev)
                if any(c is not None and f is not None and c!=f and min(c,f)<83 for c,f in zip(u[z],h)): continue
                if agree(u[z]+l,h+r,rev): out.add((x,y,z,i,j,g))
    return out

def same(p,m,n,z,A,B,rev):
    base=p['crib'][z][30:]
    options=set()
    pairs=[]
    for (s,b,x),(t,d,y) in product(A,B):
        u,v=avoid([z],x),avoid([z],y)
        if agree(u,v,rev):
            pairs.append((precompute(m,s,b[z],rev),precompute(n,t,d[z],rev),u,v))
    for f,k,w in variants(base):
        if k>=23 and k<=25: continue
        m1=clockmask(w)
        for j,g,h in rotations(w):
            m2=clockmask(h)
            for a,b,u,v in pairs:
                left=[row[t] for row,t in zip(a[m1],w)]
                right=[row[t] for row,t in zip(b[m2],h)]
                if any(c is not None and d is not None and c!=d and min(c,d)<83 for c,d in zip(left,right)): continue
                if agree(left+u,right+v,rev):
                    options.add((f+30,k,j,g))
                    break
    return options

def run():
    start=cpu()
    grids=data()
    obj={}
    for pair in [2,9]:
        p,r=grids[pair-1]
        moves,_=allmoves(pair,r)
        orders=read('project')['rows'][str(pair)]['pairs']
        results=[]
        for rev in (False,True):
            times=Counter()
            groups={}
            for y,m in enumerate(moves,1):
                groups[y],time=solve.timed(lambda:list(banks(p,m,rev)),limit=30)
                times[y]+=time
            table=index(groups,rev)
            print(pair,rev,'pairs',sum(map(len,table.values())),cpu()-start,flush=True)
            out=set()
            for y,items in table.items():
                a,t=solve.timed(different,p,moves[y-1],y,groups,items,rev,limit=30)
                times[y]+=t
                out.update(a)
            other=set()
            if pair==9:
                for z,a,b in orders:
                    for x,y in [(a,b),(b,a)]:
                        h,t=solve.timed(same,p,moves[x-1],moves[y-1],z,groups[x],groups[y],rev,limit=30)
                        times[y]+=t
                        other.update((x,y,z,*k) for k in h)
            assert max(times.values())<30
            print(pair,rev,len(out),len(other),max(times.values()),cpu()-start,flush=True)
            results.append((sorted(out),sorted(other),times))
        assert results[0][:2]==results[1][:2]
        out,other,_=results[0]
        obj[pair]=dict(different=out,same=other,times=[a[-1] for a in results])
        save('rotatefilter.json',dict(cpu=cpu()-start,rows=obj))
if __name__=='__main__': run()
