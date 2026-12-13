"""Filter the full menu with integer slack and solve the residual exactly."""
from mixed import *
from functools import lru_cache

def reduce(rows,masks,name,target):
    strict=strict_idx()
    if name in ('pools','cells'):
        cert=read_json(OUT/f'bound_{name}.json')
        costs=(masks!=0).astype(np.int64) if name=='pools' else np.array([i.bit_count() for i in range(512)])[masks]
    else:
        cert=read_json(OUT/f'price_{name}.json')
        costs=np.ones(len(rows),dtype=np.int64) if name=='groups' else np.count_nonzero(rows,axis=1)
        costs[strict]=0
    y=np.array([0,*cert['weights']],dtype=np.int64)
    excess=maxima(rows,y)-costs*1000000
    high=int(excess.max())
    assert high==cert['maximum']
    budget=target*1000000-int(y.sum())+27*high
    assert target*1000000-budget==cert['numerator']
    ids=np.flatnonzero(excess>=high-budget)
    print(name,target,'budget',budget,'columns',len(ids),'costs',Counter(costs[ids].tolist()),flush=True)
    return rows[ids],costs[ids],high-excess[ids],budget

def residual(rows,costs,slack,budget,target,timeout=60):
    # Choose the least-supported label; condition by exact cost, capacity and slack.
    start=time.monotonic()
    keys=[sum(1<<(int(a)-1) for a in row if a) for row in rows]
    costs=costs.tolist()
    slack=slack.tolist()
    by=[[] for _ in range(83)]
    for i,r in enumerate(rows):
        if costs[i]>target:continue
        for a in r:
            if a:by[int(a)-1].append(i)
    for lst in by:lst.sort(key=lambda i:(slack[i],-costs[i]))
    nodes=0
    @lru_cache(maxsize=400000)
    def dfs(left,slots,rem,b):
        nonlocal nodes
        nodes+=1
        if not nodes%256 and time.monotonic()-start>timeout:raise TimeoutError
        if not left:return () if slots==0 and rem>=0 else None
        if slots<=0 or not slots<=left.bit_count()<=5*slots:return
        best=None
        bits=left
        while bits:
            one=bits&-bits
            bits^=one
            avail=[]
            for j in by[one.bit_length()-1]:
                if slack[j]>b:break
                if costs[j]<=rem and keys[j]&left==keys[j]:
                    avail.append(j)
                    if best and len(avail)>=len(best):break
            if not avail:return
            if best is None or len(avail)<len(best):best=avail
            if len(best)==1:break
        for j in best:
            sol=dfs(left^keys[j],slots-1,rem-costs[j],b-slack[j])
            if sol is not None:return (j,)+sol
    try:
        sol=dfs((1<<83)-1,27,target,budget)
        status='SAT' if sol else 'UNSAT'
    except TimeoutError:
        status='UNKNOWN'
        sol=None
    res=dict(status=status,nodes=nodes,columns=len(rows),seconds=time.monotonic()-start)
    if sol:
        res['cover']=[[int(a)-1 for a in rows[i] if a] for i in sol]
        res['padded']=verify(csv_bodies(),res['cover'],True)
    print(status,nodes,res['seconds'],flush=True)
    return res

if __name__=='__main__':
    rows,mask=table()
    name=sys.argv[1]
    target=int(sys.argv[2])
    t=time.monotonic()
    red=reduce(rows,mask,name,target)
    if len(red[0])<500000:
        result=residual(*red,target)
        result['total_seconds']=time.monotonic()-t
        save(f'residual_{name}{target}',result)
