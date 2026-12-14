"""Generate two-substitution prefix proof obligations. Reconcile both audits."""
from draws import *
import subprocess,sys,math,time

def prepare(cases):
    jobs=[]
    records=[]
    for i,c in enumerate(read(OUT/'stress.json')['rows']):
        for p,r in c['extrema'].items():
            low=sorted(u-v for u,v,_,_ in r)[1]
            high=10000
            for _ in range(50):
                mid=(high+low)/2
                if sum(min(u,v+mid) for u,v,_,_ in r)-8*mid>=1:low=mid
                else:high=mid
            price=low
            assert sum(min(u,v+price) for u,v,_,_ in r)-8*price>=0.99999
            costs=[]
            for j,(u,v,t,y) in enumerate(r):
                w=cases[i]['wire'][j]
                base=(len(w)-3)*running.PENALTY
                target=min(u,v+price)-2*price
                assert base>=target-price
                need=max(0,math.ceil((target-base)/20.723265))
                if need:jobs.append((i,int(p),j,need))
                costs.append([u,v,base+need*20.723265,base])
            records.append((price,costs))
    return jobs,records

def main():
    start=time.monotonic()
    cases=generate(sources()[0],'development',False)
    jobs,records=prepare(cases)
    mode=sys.argv[1]
    if mode=='audit':
        first=read(OUT/'two0.json')
        second=read(OUT/'two1.json')
        assert first['jobs']==second['jobs']==list(map(list,jobs))
        assert first['checks']==second['checks']
        assert all(r[0] for r in first['checks'])
        floors=[]
        for price,costs in records:
            dp=[0.0]*9
            for row in costs:
                dp=[min(row[j]+dp[k-j] for j in range(min(k,3)+1)) for k in range(9)]
            floors.append(dp[-1])
        print(len(jobs),min(floors),sum(r[1] for r in first['checks']))
        write(OUT/'two.json',dict(floors=floors,prices=[r[0] for r in records]))
        return
    lines=[]
    for i,p,j,need in jobs:
        w=cases[i]['wire'][j]
        lines.append(' '.join(map(str,[*running.PAIRS[p],need,len(w),*w])))
    print(mode,len(jobs),max(t[-1] for t in jobs),flush=True)
    raw=subprocess.check_output([BULK/'two']+(['ring'] if mode=='1' else []),
                                input='\n'.join(lines)+'\n',text=True).splitlines()
    last=raw.pop()
    checks=[list(map(int,r.split())) for r in raw]
    print(last,len(checks),sum(1-r[0] for r in checks),flush=True)
    write(OUT/f'two{mode}.json',dict(cpu=last,wall=time.monotonic()-start,jobs=jobs,checks=checks))
    assert last!='CAP' and float(last)<1500 and len(checks)==len(jobs)

if __name__=='__main__':main()
