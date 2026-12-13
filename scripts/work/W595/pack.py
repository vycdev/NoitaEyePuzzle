from subsets import *
from verify import catalog,load

def pack(codes,y,high,s,limit):
    with open(BULK/'subset.bin','wb') as f:codes.tofile(f)
    inp=' '.join(map(str,[high,595+s,limit,*y[1:]]))
    lines=subprocess.check_output([BULK/'pack',BULK/'subset.bin'],input=inp.encode()).decode().splitlines()
    status,nodes,kept=map(int,lines[0].split())
    extra=dict(nodes=nodes,kept=kept,weights=y[1:].tolist(),maximum=high,numerator=int(y.sum()))
    if status==1:
        w=[list(map(int,l.split())) for l in lines[1:]]
        return dict(status='YES',cover=w,allowed=check(w,s),nodes=nodes,kept=kept)
    return dict(status='REJECT' if status==0 else 'UNKNOWN',**extra)

def attempt(codes,s):
    rng=np.random.default_rng(s+595)
    length=len(codes)
    rows=np.column_stack([((codes>>k)&127).astype(np.uint8) for k in (0,7,14,21,28)])
    active=codes<128**2
    active[rng.choice(length,min(1500,length),replace=False)]=True
    best=-999
    for step in range(50):
        ids=np.flatnonzero(active)
        mat=incidence(rows[ids],False)
        lp=linprog(np.ones(len(ids)),A_eq=mat,b_eq=np.ones(83),method='highs-ds',
                   options={'threads':1,'presolve':False})
        assert lp.success
        y=np.r_[0,np.rint(lp.eqlin.marginals*1000000).astype(np.int64)]
        prices=maxima(rows,y)
        high=int(prices.max())
        num=int(y.sum())
        if num>27*high:
            return dict(status='NO',weights=y[1:].tolist(),maximum=high,numerator=num)
        if num/high>best:
            best=num/high
            best_y=y
            cap=high
        if high<=1000010:break
        hot=np.flatnonzero(prices>1000010)
        if len(hot)>350:
            active[rng.choice(hot,150,replace=False)]=True
            hot=hot[np.argpartition(prices[hot],-200)[-200:]]
        active[hot]=True
    return pack(codes,best_y,cap,s,1200)

def main():
    t=time.monotonic()
    bins=catalog()
    data=read_json(BULK/'subsets.json') if (BULK/'subsets.json').exists() else dict(records={})
    records=data['records']
    status={}
    def add(s,item):
        for z in range(512):
            if item['status']=='YES' and z&item['allowed']==z:status[z]='YES'
            if item['status'] in ('NO','REJECT') and z&s==s:status[z]='NO'
    for k,item in records.items():add(int(k),item)
    for k in range(9,-1,-1):
        for combo in combinations(range(9),k):
            s=sum(1<<j for j in combo)
            if s in status:continue
            start=time.monotonic()
            codes=np.concatenate([p for j,p in enumerate(bins) if j&s==0])
            r=attempt(codes,s)
            r.update(rows=len(codes),seconds=time.monotonic()-start)
            records[str(s)]=r
            add(s,r)
            print(k,s,r['status'],r.get('nodes'),len(status),round(r['seconds'],3),flush=True)
            data['pack_seconds']=time.monotonic()-t
            save('packed',data)
    print(Counter(status.values()),'unknown',set(range(512))-status.keys())
if __name__=='__main__':main()
