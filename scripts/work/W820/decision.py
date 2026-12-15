"""Anonymous partition test. No letter labels. Save only counts and bounds."""
from functools import lru_cache
import math
import resource
import subprocess
from model import *

UNIT = math.lcm(*range(1,83))


def cpu():
    t = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+t.ru_utime+t.ru_stime


def members(mask):
    while mask:
        yield (mask & -mask).bit_length()-1
        mask &= mask-1


def pop(mask):
    return bin(mask).count('1')


def wire(n,p,mode,q,L,ev):
    return ' '.join(map(str,it.chain((n,p,mode,q,L,len(ev)),it.chain.from_iterable(ev))))+'\n'


def parse(n,L,line):
    values = iter(map(int,line.split()))
    def mask():
        return next(values) + (next(values)<<64)
    graph = {}
    local = {}
    for m in range(2,L+1):
        local[m] = mask()
        live = mask()
        graph[m] = {r:mask() for r in members(live)}
        assert not (live & ~local[m])
    assert next(values,None) is None
    return local, graph


def graphs(cases):
    data = ''.join(wire(*v) for v in cases)
    r = subprocess.run([str(GEN/'check')],input=data,text=True,stdout=subprocess.PIPE,check=True)
    lines = r.stdout.splitlines()
    assert len(lines)==len(cases)
    return [parse(n,L,line) for (n,p,mode,q,L,ev),line in zip(cases,lines)]


def bounds(n,L,local,graph):
    pre, post = 0,0
    sizes = [1]*n
    for m in range(2,L+1):
        pre |= local[m]
        for x in graph[m]:
            post |= 1<<x
            sizes[x]=m
    # Charge each rank 1 / max feasible size. In any partition, sum(1 / actual size) = A.
    lo = (sum(UNIT//s for s in sizes)+UNIT-1)//UNIT
    return [n-pop(pre), n-pop(post), lo, max(sizes)]


def groups_at(x,remaining,graph,L):
    def extend(pool,k,adj,mask):
        if not k:
            yield mask
            return
        while pop(pool)>=k:
            r = pool & -pool
            pool -= r
            yield from extend(pool & adj[r.bit_length()-1],k-1,adj,mask|r)
    for m in range(L,1,-1):
        adj = graph[m]
        if x in adj:
            yield from extend(remaining&adj[x],m-1,adj,1<<x)
    yield 1<<x


def solve(n,A,graph):
    """Choose one rank and try every complete compatible group containing it."""
    @lru_cache(None)
    def rec(mask,savings):
        if savings==0:
            return tuple(1<<x for x in members(mask))
        if savings>=pop(mask):
            return None
        L = min(savings+1,n-A+1)
        options = {}
        for x in members(mask):
            options[x]=sum(pop(graph[m].get(x,0) & mask) for m in range(2,L+1))
        if sum(v>0 for v in options.values())<=savings:
            return None
        x=min(options,key=options.get)
        for group in groups_at(x,mask,graph,L):
            rest=rec(mask^group,savings+1-pop(group))
            if rest is not None:
                return (group,)+rest
        return None
    return rec((1<<n)-1,n-A)


def second(n,A,graph):
    # Independent exhaustive enumeration of savings using a sorted list of cliques.
    pools = []
    for m in range(2,n-A+2):
        adj=graph[m]
        for subset in it.combinations(adj,m):
            if all(adj[u]>>v&1 for u,v in it.combinations(subset,2)):
                pools.append((sum(1<<x for x in subset),m-1))
    @lru_cache(None)
    def dfs(left,need,i):
        if need==0:
            return True
        if need>=pop(left):
            return False
        for j in range(i,len(pools)):
            mask,d=pools[j]
            if d<=need and left&mask==mask and dfs(left-mask,need-d,j+1):
                return True
        return False
    return dfs((1<<n)-1,n-A,0)


def verify(case,pools):
    """Fill unused ordinals in increasing order and emit every rank afresh."""
    n,p,mode,q,L,ev=case
    assert sum(map(pop,pools))==n and set(it.chain.from_iterable(map(members,pools)))==set(range(n))
    where={y:j for j,mask in enumerate(pools) for y in members(mask)}
    tables=[[[None]*pop(group) for group in pools] for _ in range(q)]
    for y,x,s in ev:
        j=where[y]
        row=tables[x%q][j]
        o=c.ordinal(s,len(row),mode,p)
        assert row[o] in (None,y)
        row[o]=y
    for orders in tables:
        for mask,row in zip(pools,orders):
            free=iter(sorted(set(members(mask))-set(row)))
            row[:]=[next(free) if r is None else r for r in row]
            assert sum(1<<r for r in set(row))==mask
    for y,x,s in ev:
        row=tables[x%q][where[y]]
        u,v=divmod(s*(len(row)-mode),p)
        assert row[u+int(mode and 2*v>=p)]==y
    return tables,where


def run():
    data={}
    for pid,d,msgs in packets():
        start=cpu()
        results={}
        for setting in MENU:
            i,rule,mode=setting
            base,stop=PAIRS[i]
            B=d[base]
            tr,ev=visits(B,rule,msgs,stop)
            key=label(setting)
            if ev is None:
                results[key]='barred'
                continue
            cases=[(N,P,mode,q,56,ev) for q in QS]
            parts=graphs(cases)
            per_q=[]
            for case,(local,graph) in zip(cases,parts):
                per_a=[]
                for A in c.WIDTHS:
                    u,v,lo,m=bounds(N,N-A+1,local,graph)
                    assert lo>=min(v+1,N)
                    if u>=A or v>=A or lo>A:
                        status='local' if u>=A else 'peel' if v>=A else 'charge'
                    else:
                        witness=solve(N,A,graph)
                        if witness:
                            assert len(witness)==A
                            orders,where=verify(case,witness)
                            st=w.start_of(*rule)
                            for msg,row in zip(msgs,tr):
                                out,_=emit(B,rule,mode,stop,msg[:st],[where[r] for r,x in row],orders)
                                assert out==msg
                            status='compatible'
                        else:
                            assert not second(N,A,graph)
                            status='search'
                    per_a.append([u,v,lo,m,status])
                per_q.append(per_a)
            results[key]=dict(unseen=N-len(set(y for y,x,s in ev)),tests=per_q)
            for small,big in zip(parts,parts[1:]):
                for m,adj in small[1].items():
                    assert all(r in big[1][m] and mask&~big[1][m][r]==0 for r,mask in adj.items())
        data[pid]=dict(cpu=cpu()-start,results=results)
        print(pid,data[pid]['cpu'],c.Counter(z[-1] for v in results.values() if v!='barred'
                                          for row in v['tests'] for z in row),flush=True)
    save('main',dict(q=QS,A=c.WIDTHS,fields=['forced_local','forced_peel','lower_A','max_size','stage'],packets=data))


if __name__=='__main__':
    run()
