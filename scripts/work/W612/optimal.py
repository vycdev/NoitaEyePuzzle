"""Enumerate price-tight connected partitions, then recombine to 27 pools."""
from check import *
from audit import residues
from tight import pace
B,C,_=load()
edges=list(chain(*C))
pairs=Counter(tuple(sorted(e)) for e in edges if e[0]!=e[1])
raw=json.loads((OUT/'packing.json').read_text())[-1]['stock']
y=raw['dual']
s=raw['scale']
def tight_menu():
    rows=[tuple(map(int,l.split())) for l in (ROOT/'generated/work_W612/rows.txt').read_text().splitlines()]
    rows.extend((x,) for x in range(83))
    return [r for r in rows if sum(y[x] for x in r)==s*sum(pairs[e] for e in combinations(r,2))]

def partitions_exact(rows,reverse=False):
    by=[[] for _ in range(83)]
    for r in rows:
        mask=sum(1<<x for x in r)
        for x in r:by[x].append((mask,r))
    stats=Counter()
    def go(left):
        stats['nodes']+=1
        if stats['nodes']>2000000:raise TimeoutError
        if not left:
            yield ()
            return
        inds=[x for x in range(83) if left>>x&1]
        x=min(inds,key=lambda a:(len(by[a]),-a if reverse else a))
        for mask,r in by[x]:
            if mask&left==mask:
                for sol in go(left^mask):yield (r,)+sol
    return go((1<<83)-1),stats

@lru_cache(None)
def level(r):
    if not all(residues(w,r,2) for w in B):return 0
    return 1 if all(residues(w,r,1) for w in B) else 2

def combinations_allowed(blocks):
    # Recursively grow unions by increasing block index.
    def go(start,mask,r):
        for j in range(start,len(blocks)):
            b=blocks[j]
            if len(r)+len(b)>5 or any(tuple(sorted((x,y))) in pairs for x in b for y in r):continue
            u=tuple(sorted(r+b))
            t=level(u)
            if t:
                m=mask|(1<<j)
                yield m,u,t
                if len(u)<5:yield from go(j+1,m,u)
    return list(go(0,0,()))

def count(blocks,menu,reverse):
    n=len(blocks)
    incident=[[] for _ in blocks]
    for m,r,t in menu:
        for i in range(n):
            if m>>i&1:incident[i].append((m,r,t))
    @lru_cache(None)
    def dp(left,joins):
        if not left:return (1,(0,0),()) if joins==0 else (0,None,None)
        if bin(left).count('1')<=joins:return 0,None,None
        idx=[x for x in range(n) if left>>x&1]
        pivot=min(idx,key=lambda a:(len(incident[a]),-a if reverse else a))
        total=0;best=None;cover=None
        for m,r,t in incident[pivot]:
            if left&m!=m:continue
            rem=joins+1-bin(m).count('1')
            if rem<0:continue
            k,value,tail=dp(left^m,rem)
            if k:
                total+=k
                cost=(value[0]+(t==2),value[1]+len(r)*(t==2))
                if best is None or cost<best:best=cost;cover=(r,)+tail
        return total,best,cover
    return dp((1<<n)-1,n-27)

def direct(blocks):
    # Independent route: count only disjoint nonsingleton unions,
    # leaving every unused block as its own pool.
    spare=len(blocks)-27
    def allowed(b):
        row=tuple(sorted(chain(*(blocks[i] for i in b))))
        if len(row)>5:return False
        if sum(pairs[e] for e in combinations(row,2))!=sum(y[x] for x in row)//s:return False
        return all(phases(w,row,2) for w in B)
    short=[i for i,r in enumerate(blocks) if len(r)<=4]
    available=[(sum(1<<j for j in b),k-1) for k in range(2,min(5,spare+1)+1)
               for b in combinations(short,k) if allowed(b)]
    def walk(start,used,remaining):
        if remaining==0:return 1
        return sum(walk(j+1,used|m,remaining-cost) for j,(m,cost) in
                   enumerate(available[start:],start) if cost<=remaining and not used&m)
    return walk(0,0,spare)

def main():
    menu=tight_menu()
    it,stats=partitions_exact(menu)
    sols=[tuple(sorted(p)) for p in it]
    other,stats2=partitions_exact(menu,True)
    assert sorted(sols)==sorted(tuple(sorted(p)) for p in other)
    print(len(menu),len(sols),stats,stats2)
    out=[];seen=set()
    for i,blocks in enumerate(sols):
        choices=combinations_allowed(blocks)
        total,best,cover=count(blocks,choices,False)
        assert count(blocks,choices,True)[:2]==(total,best)
        assert direct(blocks)==total
        assert total and len(cover)==27 and sorted(chain(*cover))==list(range(83))
        matched=tuple(j for j,(x,z) in enumerate(edges) if any(x in r and z in r for r in cover))
        assert len(matched)==193 and matched not in seen
        seen.add(matched)
        cuts=[];double=[]
        for r in cover:
            t=level(r)
            checks=[all(phases(w,r,u) for w in B) for u in (1,2)]
            assert t==checks.index(True)+1
            if t==2:double.append(r)
            cuts.append([pads(w,r,True,t)[0] for w in B])
        assert (len(double),sum(map(len,double)))==best
        out.append(dict(blocks=blocks,count=total,best=best,cover=cover,cuts=cuts,matched=matched))
        print(i,total,best,flush=True)
        pace()
    save('optimal',out)
    print('total',sum(r['count'] for r in out),min(r['best'] for r in out),
          'always',len(set.intersection(*map(set,seen))),'ever',len(set.union(*map(set,seen))))

if __name__=='__main__':
    t=time.monotonic()
    main()
    print(time.monotonic()-t)
