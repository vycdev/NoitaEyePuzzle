"""One pooled count of alternating windows, length >=5."""
from screen import *

def score(packet):
    total=0
    for x,segs in zip(packet,segments):
        for a,b in segs:
            r=0
            for i in range(a+2,b):
                u,v,w=x[i-2],x[i-1],x[i]
                if u!=w and (u<v)==(w<v):
                    total+=max(0,r-1)
                    r+=1
                else:
                    r=0
    return total

def extend(packet):
    lengths=Counter()
    for x,f in zip(packet,free):
        allowed=set(f)
        for i in f:
            if i+1 not in allowed:
                continue
            up=x[i]<x[i+1]
            j=i+2
            while j in allowed and x[j]!=x[j-2] and ((x[j]>x[j-1])!=up):
                up=not up
                if j-i>=4:
                    lengths[j-i+1]+=1
                j+=1
    assert sum(lengths.values())==score(packet)
    return lengths

def run(packet,tag,n):
    check(packet)
    lengths=extend(packet)
    obs=sum(lengths.values())
    result=dict(score=obs,lengths=dict(sorted(lengths.items())))
    ps=[]
    for arm in ['N','R']:
        stats=[]
        for i in range(n):
            g=rng('long-'+tag+'-'+arm,i)
            if arm=='N':
                y=shuffle(g)
            else:
                r=order(g)
                y=[[r[v] for v in x] for x in packet]
            if tag=='eye' or i==0:
                extend(y)
            stats.append(score(y))
        stats.sort()
        h=sum(v>=obs for v in stats)
        ps.append((h+1)/(n+1))
        result[arm]=dict(ge=h,p=ps[-1],mean=mean(stats),sd=pstdev(stats),
                         central=[stats[int(n*t)] for t in (.025,.975)])
        if tag=='eye':
            result[arm]['histogram']=dict(sorted(Counter(stats).items()))
    if tag=='eye':
        primary=json.loads((OUT/'screen.json').read_text())['eye']
        tests=sorted([(primary[a]['p'],0) for a in ('N','R')]+[(p,1) for p in ps])
        rejected=0
        for k,(p,secondary) in enumerate(tests):
            if p>.05/(4-k):
                break
            rejected+=secondary
        result['hit']=rejected==2
    else:
        result['hit']=max(ps)<=.0125
    return result

if __name__=='__main__':
    start=time.monotonic()
    report={}
    for arm in ['neg','pos']:
        cases=[]
        for i in range(24):
            packet=shuffle(rng('long-'+arm,i))
            if arm=='pos':
                plant(packet)
            cases.append(run(packet,arm+str(i),199))
        report[arm]=cases
        report[arm+'_hits']=sum(c['hit'] for c in cases)
        print(arm,report[arm+'_hits'],flush=True)
    if report['neg_hits']<=2 and report['pos_hits']>=18:
        report['eye']=run(eye,'eye',999)
        print(report['eye']['score'],report['eye']['lengths'])
    report['seconds']=time.monotonic()-start
    (OUT/'long.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['seconds'])
