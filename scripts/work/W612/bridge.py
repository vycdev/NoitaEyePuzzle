"""Enumerate price-admissible pieces and enforce local vertex-cover costs."""
from interval import *
def catalogue(data,cert,budget,target):
    keys,rows,terms,local=data
    g,rem=slacks(data,cert,budget)
    rem+=(cert['upper']-target)*cert['scale']
    price={(j,x,tuple(t)):v for (j,x,t),v in cert['prices']}
    penalty=cert['penalty']
    statuses=[]
    touched=[[] for _ in range(83)]
    for j,(group,ee) in enumerate(zip(groups,inc)):
        signs={ranks[x] for x in group}
        for x in signs:touched[x].append(j)
        patterns_here=[]
        for m,cost in patterns(group,ee).items():
            val=cost*penalty
            for x in signs:
                subset=tuple(sorted({a for i in m if x in pairs[i] for a in pairs[i] if a!=x}))
                if subset:val+=price[j,x,subset]
            patterns_here.append((val,cost,set(m)))
        low=min(x[0] for x in patterns_here)
        statuses.append(sorted((v-low,c,m) for v,c,m in patterns_here if v-low<=rem))
    candidates=[]
    support={i for _,i in cert['support']}
    for idx in list(map(int,np.flatnonzero(g<=rem)))+list(range(-1,-84,-1)):
        r=rows[idx] if idx>=0 else (-idx-1,)
        gap=int(g[idx]) if idx>=0 else cert['y'][r[0]]
        if gap>rem:continue
        effects={}
        forced=gap
        for j in set(chain(*(touched[x] for x in r))):
            terms=[(k,set(pairs[k])<=set(r)) for k in inc[j] if set(r).intersection(pairs[k])]
            mask=sum(1<<a for a,(_,_,m) in enumerate(statuses[j]) if all((k in m)==b for k,b in terms))
            if not mask:break
            effects[j]=mask
            forced+=statuses[j][(mask&-mask).bit_length()-1][0]
            if forced>rem:break
        else:candidates.append((idx not in support,forced,gap,r,effects))
    return sorted(candidates),statuses,rem

def dfs_case(data,cert,budget,target,reverse):
    candidates,statuses,rem=catalogue(data,cert,budget,target)
    by=[0]*83
    for bit,(_,_,_,r,_) in enumerate(candidates):
        for x in r:by[x]|=1<<bit
    stats=Counter()
    def dfs(left,avail,free,chosen,domains):
        stats['nodes']+=1
        if stats['nodes']>250000:raise TimeoutError
        if not left:
            stats['leaves']+=1
            if len(chosen)<27:return
            if len(exceptions(chosen))>budget or 515-sum(map(len,mismatches(chosen,C)))<target:return
            stats['feasible']+=1
            full=complete([r for r in chosen if len(r)>1],True,'interior'+str(budget),tries=50)
            if full:
                full['exceptions']=exceptions(full['cover'])
                full['score']=515-sum(map(len,mismatches(full['cover'],C)))
                assert len(full['exceptions'])<=budget and full['score']>=target
                return full
            raise RuntimeError('completion failed')
        pivot=min(left,key=lambda x:((avail&by[x]).bit_count(),-x if reverse else x))
        opts=avail&by[pivot]
        while opts:
            bit=opts&-opts
            opts-=bit
            _,_,delta,r,effects=candidates[bit.bit_length()-1]
            price=free-delta
            if price<0:continue
            updated=domains.copy()
            for j,mask in effects.items():
                a=domains[j]
                b=a&mask
                if not b:break
                if a!=b:
                    price-=statuses[j][(b&-b).bit_length()-1][0]-statuses[j][(a&-a).bit_length()-1][0]
                    if price<0:break
                    updated[j]=b
            else:
                more=avail
                for x in r:more&=~by[x]
                hit=dfs(left.difference(r),more,price,chosen+[r],updated)
                if hit:return hit
    try:
        witness=dfs(set(range(83)),(1<<len(candidates))-1,rem,[],[(1<<len(s))-1 for s in statuses])
        status='yes' if witness else 'no'
    except TimeoutError:
        status='cap';witness=None
    print(budget,target,reverse,len(candidates),stats,status,flush=True)
    return dict(target=target,remaining=rem,eligible=len(candidates),status=status,stats=stats,witness=witness)

if __name__=='__main__':
    t=time.monotonic()
    certs=json.loads((OUT/'interval.json').read_text())
    data=build()
    out={}
    for b in range(128,135):
        r=certs[str(b)]
        runs=out[b]=[]
        for target in range(r['upper'],r['upper']-4,-1):
            test=dfs_case(data,r,b,target,False)
            runs.append(test)
            save('bridge',out)
            if test['status']!='no':break
            replay=dfs_case(data,r,b,target,True)
            assert replay['status']=='no'
            test['reverse']=replay['stats']
        save('bridge',out)
    print(time.monotonic()-t)
