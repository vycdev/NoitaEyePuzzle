"""Second single-worker runner; estimator control jobs in reverse order."""
from tl1317_common import *
def run():
    clock('companion_before',launch=True)
    jobs=[]
    for arm in ('mask0','mask1','shifted'):
        for i,lang in enumerate(('en','en','fi','fi')):
            p=read(G/'inputs'/f's1_{i}_{lang}_unknown.json');p=dict(p,crib=[row[:] for row in p['crib']])
            if arm.startswith('mask'):
                known=set(random.Random(131775000+i*10+int(arm[-1])).sample(range(1027),770));offset=0
                for row in p['crib']:
                    for t in range(len(row)):
                        if offset+t not in known:row[t]=None
                    offset+=len(row)
            else:p['crib']=[row[17:]+row[:17] for row in p['crib']]
            for T in (16,32,64,None):jobs.append((arm,i,T,p))
    rows=[]
    for arm,i,T,p in reversed(jobs):
        tag=f'est_{arm}_{i}_{T or "all"}';ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json')
        # Shared packet writes are identical; atomic replacement avoids a
        # transient partial read when the forward runner reaches this job.
        if not ip.exists():
            tmp=G/'tmp'/(tag+'.companion_input');write(tmp,p);tmp.replace(ip)
        else:assert read(ip)==p
        native([PY,'-B',str(ROOT/'scripts/tl1317_estimator.py'),str(ip),str(op),'all' if T is None else str(T),'30'],60,capture_output=True,text=True)
        rows.append(dict(tag=tag,output=pin(op)))
        write(R/'COMPANION.json',dict(status='RUNNING',utc=utc(),rows=rows))
        print('CONTROL_SEALED',tag,flush=True)
    write(R/'COMPANION.json',dict(status='COMPLETE',utc=utc(),rows=rows))
    clock('companion_after')
if __name__=='__main__':run()
