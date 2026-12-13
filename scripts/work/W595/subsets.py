"""Classify panel subsets requiring zero initial cuts; masks in E order."""
from bounds import *
from scipy.sparse import vstack
from itertools import combinations

def check(witness,s):
    p=verify(csv_bodies(),witness,True)
    allowed=511
    for cuts in p:
        for i,(cut,_) in enumerate(cuts):
            if cut:allowed&=~(1<<i)
    assert allowed&s==s
    return allowed

def candidate(r,limit):
    mat=incidence(r,True)
    rhs=np.r_[27,np.ones(83)]
    res=milp(np.zeros(len(r)),integrality=1,bounds=Bounds(0,1),
             constraints=LinearConstraint(mat,rhs,rhs),
             options={'time_limit':limit,'threads':1,'presolve':False,'mip_detect_symmetry':False})
    if res.x is None or res.fun>27.01:return
    cover=[[int(a)-1 for a in row if a] for row in r[res.x>0.5]]
    while len(cover)<27:
        biggest=max(cover,key=len)
        cover.append([biggest.pop()])
    return cover

def classify(rows,s):
    rng=np.random.default_rng(s+595)
    active=rows[:,2]==0
    active[rng.integers(len(rows),size=800)]=True
    for step in range(40):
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
        if lp.fun<=27.000001 and (step%3==0 or high<=1000010):
            w=candidate(rows[ids],0.3 if high>1000010 else 1)
            if w:
                return dict(status='YES',cover=w,allowed=check(w,s))
        if high<=1000010:
            good=np.flatnonzero(prices>=num-26*high)
            if len(good)>5000:good=rng.choice(good,5000,replace=False)
            active[good]=True
            w=candidate(rows[active],1)
            if w:return dict(status='YES',cover=w,allowed=check(w,s))
            break
        # One greedy independent collection of violated rows, plus top violations.
        hot=np.flatnonzero(prices>1000010)
        if len(hot)>350:
            active[rng.choice(hot,150,replace=False)]=True
            hot=hot[np.argpartition(prices[hot],-200)[-200:]]
        active[hot]=True
    return dict(status='UNKNOWN',lp=lp.fun,maximum=high,numerator=num)

def subsets():
    start=time.monotonic()
    rows,masks=table()
    order=np.argsort(masks,kind='stable')
    rows=rows[order]
    counts=np.bincount(masks,minlength=512)
    parts=np.split(rows,np.cumsum(counts)[:-1])
    del order,masks
    status={}
    records={}
    def add(s,item):
        records[s]=item
        for z in range(512):
            if item['status']=='YES' and z&item['allowed']==z:
                assert status.get(z,'YES')=='YES'
                status[z]='YES'
            if item['status']=='NO' and z&s==s:
                assert status.get(z,'NO')=='NO'
                status[z]='NO'
    old=BULK/'subsets.json'
    if old.exists():
        existing=read_json(old)
        start-=existing['seconds']
        for key,item in existing['records'].items():
            if item['status']!='UNKNOWN':add(int(key),item)
    for k in (6,5,4,3,7,2,8,1,9,0):
        for subset in combinations(range(9),k):
            s=sum(1<<x for x in subset)
            if s in status:continue
            t=time.monotonic()
            data=np.concatenate([p for i,p in enumerate(parts) if not i&s])
            item=classify(data,s)
            item.update(rows=len(data),seconds=time.monotonic()-t)
            add(s,item)
            print(k,s,item['status'],item.get('allowed'),len(status),round(item['seconds'],3),flush=True)
            save('subsets',dict(records=records,seconds=time.monotonic()-start))
    print(Counter(status.values()),'unknown',set(range(512))-status.keys())
if __name__=='__main__':subsets()
