"""Exact strict residual counts and support from two traversals of a partition DAG."""
from verify import *
from functools import lru_cache
from rosters import names

def count(roster,reverse):
    start=time.monotonic()
    w=load('price_groups')
    fee=w['weights']
    cap=w['maximum']
    raw=np.fromfile(BULK/'ranks1',dtype='<u8').tolist() if not reverse else menu(physical_bodies(),True,tickets=1)
    target=sum(1<<x for x in range(83) if x not in roster)
    room=24*cap-sum(fee[x] for x in names(target))
    cols=[]
    for c in raw:
        m=rowmask(c%(1<<54))
        if m&target==m:
            cost=cap-sum(fee[i] for i in names(m))
            assert cost>=0
            if cost<=room:cols.append((m,cost))
    index=[[] for x in range(83)]
    for m,cost in sorted(cols,key=lambda pair:pair[1]):
        for a in names(m):index[a].append((m,cost))
    fixed=sorted(names(target),key=lambda a:(len(index[a]),-a if reverse else a))
    levels=[{} for _ in range(25)]
    calls=0
    @lru_cache(None)
    def visit(left,k,budget):
        nonlocal calls
        calls+=1
        if calls%1024==0 and (calls>1000000 or time.monotonic()-start>120):raise TimeoutError
        if k==0:return int(not left and not budget)
        if not k<=left.bit_count()<=5*k:return 0
        best=None
        for a in fixed:
            if not (left>>a&1):continue
            local=[]
            for m,price in index[a]:
                if price>budget:break
                if m&left==m:local.append((m,price))
            if not local:return 0
            if best is None or len(local)<len(best):best=local
            if reverse or len(best)==1:break
        total=0
        valid=[]
        for m,price in best:
            key=(left^m,k-1,budget-price)
            value=visit(*key)
            if value:
                total+=value
                valid.append((m,key,value))
        if valid:levels[k][left,k,budget]=valid
        return total
    size=visit(target,24,room)
    reach=Counter({(target,24,room):1})
    uses=Counter()
    for k in range(24,0,-1):
        for state,arcs in levels[k].items():
            for m,key,n in arcs:
                reach[key]+=reach[state]
                uses[m]+=reach[state]*n
    assert reach[0,0,0]==size>0
    assert sum(uses.values())==size*24
    assert all(sum(uses[m] for m in uses if m>>x&1)==size for x in names(target))
    return dict(total=size,rows=len(cols),room=room,calls=calls,support=uses,seconds=time.monotonic()-start)

def run(reverse):
    data=load('independent')['rosters']['solutions']
    groups=Counter(tuple(x['roster']) for x in data)
    out=[]
    total=0
    uses=Counter()
    for r,n in groups.items():
        rec=count(r,reverse)
        print(r,n,rec['total'],rec['calls'],rec['seconds'],len(rec['support']),flush=True)
        for m,v in rec['support'].items():uses[m]+=v*n
        total+=rec['total']*n
        for x in data:
            if tuple(x['roster'])==r:
                for g in x['groups']:uses[sum(1<<a for a in g)]+=rec['total']
        out.append(dict(roster=r,splits=n,**rec))
    assert sum(uses.values())==total*27
    pairs=Counter()
    for m,v in uses.items():
        for pair in combinations(names(m),2):pairs[pair]+=v
    result=dict(counts=out,total=total,forced=[names(m) for m in sorted(uses) if uses[m]==total],
                forced_pairs=sorted(p for p,v in pairs.items() if v==total),possible_pairs=len(pairs),
                support=[[names(m),uses[m]] for m in sorted(uses)])
    print(total,result['forced'],result['forced_pairs'],result['possible_pairs'])
    save('strict_reverse' if reverse else 'strict_count',result)

if __name__=='__main__':run('reverse' in sys.argv)
