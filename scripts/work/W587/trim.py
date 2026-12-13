"""Common trimming thresholds for unrestricted word lengths."""
from reverse import *
TRIM=c.CDLL(str(BULK/'trim.dylib'))
TRIM.feasible.restype=None


def decision(y,rule,limit,detail=True):
    mode=2 if 'free' in rule else int('5' in rule)
    row=(c.c_uint64*5)()
    TRIM.feasible(y,len(y),mode,int('post' in rule),limit,row)
    nodes,best,lo,hi,k=row
    if nodes>300000000:return None,nodes
    if best>limit:return False,nodes
    if not detail:return True,nodes
    mask=lo+(hi<<64)
    pairs=witness(y,len(y)+5,rule,mask,k)
    signs=sorted(v for v in set(y) if mask>>v&1)
    assert len(set(y))-len(signs)-len(pairs)==best
    return dict(signs=signs,finalLength=k,pairs=pairs),nodes


def threshold(packet,rule,limit):
    calls={}
    priority=[5,7,4,2,8,6,1,3,0]
    def trial(l,r,record=False):
        result={}
        for i in priority[:]:
            if (i,l,r) not in calls or (record and calls[i,l,r][0] is True):
                y=packet[i]
                calls[i,l,r]=decision(y[l:len(y)-r],rule,limit,record)
            ok,nodes=calls[i,l,r]
            if ok is None:raise TimeoutError((i,l,r))
            if not ok and not record:
                priority.remove(i)
                priority.insert(0,i)
                return i
            result[PANELS[i]]=ok
        return result if record else -1
    print("first cut",limit,rule,flush=True)
    clock=trial(23,0,True)
    lo,hi=-1,min(WIDTHS)-1
    while lo+1<hi:
        mid=(lo+hi)//2
        if trial(0,mid)==-1:hi=mid
        else:lo=mid
    r=hi
    possible=[]
    rejects=[]
    for l in range(hi+1):
        if l%10==0:print("frontier",l,r,len(calls),sum(v[1] for v in calls.values()),flush=True)
        while r>0:
            failed=trial(l,r-1)
            if failed!=-1:
                rejects.append((l,r-1,failed))
                break
            r-=1
        possible.append((l+r,l,r))
        if not r:break
    score,left,right=min(possible)
    passing=trial(left,right,True)
    assert all(passing.values())
    verify={}
    for l in range(score):
        r=score-1-l
        a,b,i=next((a,b,i) for a,b,i in rejects if a>=l and b>=r)
        verify[a,b,i]=None
    for i,name in enumerate(PANELS):
        if not clock[name]:verify[23,0,i]=None
    checks=[]
    for a,b,i in verify:
        y=packet[i]
        nodes=check(y[a:len(y)-b],rule,limit+1)
        checks.append([a,b,i,nodes])
    return dict(clock=clock,trim=[score,left,right],witness=passing,exclusions=checks,
                calls=len(calls),nodes=sum(row[1] for row in calls.values()),
                verified=all(0<row[-1]<=300000000 for row in checks))


if __name__=='__main__':
    t=perf_counter()
    r=rng('trim',0)
    for i in range(120):
        y=bytes(r.sample(range(83),r.randint(3,8)))
        rule=OPTIONS[i%6]
        v=oracle(y,rule)
        assert not decision(y,rule,v-1)[0] and decision(y,rule,v)[0]
    packet,_=eyes()
    data={}
    for limit in [20,28]:
        for rule in ('pre5','post5','pre','post','prefree','postfree'):
            try:
                row=threshold(packet,rule,limit)
                print(limit,rule,row['trim'],row['verified'],row['nodes'],perf_counter()-t,flush=True)
            except TimeoutError as e:
                row=dict(cap=e.args)
                print(limit,rule,row,flush=True)
            data[str(limit)+'-'+rule]=row
            dump('trim_search.json',dict(tiny=120,results=data,seconds=perf_counter()-t))
