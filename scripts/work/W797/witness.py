"""Small additional copy certificate for all passes of 14,15,3."""
from robust import *
from functools import lru_cache

def size(m):
    return bin(m).count('1')

def witness(row,lo,hi):
    for i,j in it.combinations(range(lo,hi),2):
        x,y=row[i][2:]
        a,b=row[j][2:]
        if 255 not in (x,y,a,b) and (x==a)!=(y==b):
            return [i,j,x,y,a,b]

def prepare():
    eyes=f.inputs()
    yy=pair_ranks(eyes,f.DECKS,1)
    words=[w for w in selected() if w&7==7]
    assert len(words)==sum(row[3] for row in read('coverage')['complete'])
    trials=[]
    for w in words:
        h=w>>5
        cell=w>>3&3
        z=Literal(f.DECKS[9 if cell<2 else 82],eyes).read(h,cell%2)
        rows=rows_of(z)
        slots,flags=local_maps(yy[cell//2],h,cell%2)
        assert all(flags[:3])
        for r,(p,a,q,b,n) in zip(rows,SEQ):
            for i,(_,_,x,y) in enumerate(r):
                assert slots[p][a+i]==(x if x!=255 else None)
                assert slots[q][b+i]==(y if y!=255 else None)
        trials.append(rows)
    intervals=[]
    for t,(_,_,_,_,n) in enumerate(SEQ[3:],3):
        for lo,hi in it.combinations(range(n+1),2):
            mask=0
            for i,rows in enumerate(trials):
                r=rows[t]
                bad=witness(r,lo,hi) is not None
                assert bad!=direct(r[lo:hi])
                mask+=bad<<i
            intervals.append((hi-lo,t,lo,mask))
    return words,trials,intervals

def primary(intervals,goal):
    # Search by uncovered setting, keeping the stretch-use restriction.
    menu=[]
    for d,t,a,m in sorted(intervals):
        if m and not any(g==t and m|v==v for _,g,_,v in menu):
            menu.append((d,t,a,m))
    bybit=[sorted([z for z in menu if z[3]>>i&1],key=lambda z:-size(z[3])/z[0])
           for i in range(size(goal))]
    @lru_cache(None)
    def cover(left,used,cost):
        if not left:return ()
        cand=None
        for i,opts in enumerate(bybit):
            if left>>i&1:
                possible=[z for z in opts if z[0]<=cost and not used>>z[1]&1]
                if not possible:return None
                if cand is None or len(possible)<len(cand):
                    cand=possible
        # Fractional bound on how many uncovered cases can be reached.
        if not any(d*size(left)<=cost*size(m&left) for d,t,a,m in menu
                   if d<=cost and not used>>t&1):
            return None
        for d,t,a,m in cand:
            rest=cover(left&~m,used|1<<t,cost-d)
            if rest is not None:
                return ((d,t,a,m),)+rest
    for cost in range(1,1+sum(z[4] for z in SEQ[3:])):
        solution=cover(goal,0,cost)
        if solution is not None:
            return solution,cover.cache_info().misses
    raise AssertionError('No cover')

def verify(intervals,goal,budget):
    # Different search. Enumerate nonincreasing partitions of the cost.
    # For each possible part length, bound its maximum contribution by
    # the largest single set. At each node recompute against uncovered rows.
    options={}
    for d,t,a,m in intervals:
        if m:
            options.setdefault(d,set()).add((m,t))
    maxima={d:max(size(m) for m,t in choices) for d,choices in options.items()}
    cost=Counter()
    def test(left,parts,used):
        cost['nodes']+=1
        if not left:return True
        if not parts or sum(maxima[d] for d in parts)<size(left):
            return False
        d=parts[0]
        need=size(left)-sum(maxima[j] for j in parts[1:])
        for m,t in options[d]:
            if t not in used and m&left and size(m&left)>=need:
                if test(left&~m,parts[1:],used|{t}):return True
        return False
    def partitions(remaining,limit,parts,reach):
        if reach>=size(goal):
            cost['tested']+=1
            assert not test(goal,parts,set())
        cost['partitions']+=1
        for d in options:
            if d<=min(limit,remaining):
                partitions(remaining-d,d,parts+[d],reach+maxima[d])
    partitions(budget,budget,[],0)
    return dict(maxima=maxima,cost=cost)

def names(solution):
    return [[ORDER[t],a,a+d-1,SEQ[t][1]+a,SEQ[t][3]+a,size(m)] for d,t,a,m in solution]

def run():
    t0=time.monotonic()
    words,rows,intervals=prepare()
    goal=(1<<len(words))-1
    singles=[z for z in intervals if z[3]==goal]
    full=[ORDER[t] for d,t,a,m in singles if d==SEQ[t][-1]]
    print('single',len(singles),full,flush=True)
    solution,nodes=primary(intervals,goal)
    length=sum(d for d,t,a,m in solution)
    print('optimum',length,names(solution),nodes,flush=True)
    checks=verify(intervals,goal,length-1)
    records=[]
    for i,w in enumerate(words):
        d,t,a,m=next(z for z in solution if z[3]>>i&1)
        records.append([w>>5,CELLS[w>>3&3],ORDER[t],*witness(rows[i][t],a,a+d)])
    dump('witness',dict(trials=len(words),intervals=len(intervals),single_count=len(singles),
                        singles=names([min(singles)]) if singles else [],full=full,
                        length=length,chosen=names(solution),primary_nodes=nodes,
                        independent=checks,records=records,seconds=time.monotonic()-t0))
    print(checks)
if __name__=='__main__':
    run()
