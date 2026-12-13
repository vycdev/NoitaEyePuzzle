"""Average number of cut levels crossed on both steps."""
from screen import *

def score(y):
    weight=n=0
    for x,w in zip(y,windows):
        for i,_ in w:
            a,b,c=x[i:i+3]
            if a!=c:
                n+=1
                if (b-a)*(b-c)>0:
                    weight+=min(abs(b-a),abs(b-c))
    return weight,n

def verify(y):
    count=den=0
    for x,f in zip(y,free):
        allowed=set(f)
        masks=[(1<<j)-1 for j in x]
        jumps=[a^b for a,b in zip(masks,masks[1:])]
        for j in f:
            if j-1 in allowed and j+1 in allowed and x[j+1]!=x[j-1]:
                count+=bin(jumps[j-1]&jumps[j]).count('1')
                den+=1
    assert (count,den)==score(y)

def trial_cuts(x,tag,n):
    check(x)
    verify(x)
    a,b=score(x)
    data=dict(total=[a,b])
    for arm in ['N','R']:
        stats=[]
        for i in range(n):
            g=rng('cuts-'+tag+'-'+arm,i)
            if arm=='N':
                y=shuffle(g)
            else:
                r=order(g)
                y=[[r[v] for v in z] for z in x]
            if i==0 or tag=='eye':
                verify(y)
            stats.append(score(y))
        h=sum(u*b>=v*a for u,v in stats)
        vals=sorted(u/v for u,v in stats)
        data[arm]=dict(p=(h+1)/(n+1),ge=h,mean=mean(vals),sd=pstdev(vals),
                       central=[vals[int(p*n)] for p in (.025,.975)])
    data['hit']=max(data[arm]['p'] for arm in ('N','R'))<=.05/6
    if tag=='eye':
        tests=[(data[arm]['p'],1) for arm in ('N','R')]
        for name in ['screen','long']:
            other=json.loads((OUT/(name+'.json')).read_text())['eye']
            tests.extend((other[a]['p'],0) for a in ('N','R'))
        hits=0
        for k,(p,target) in enumerate(sorted(tests)):
            if p>.05/(6-k):
                break
            hits+=target
        data['hit']=hits==2
    return data

if __name__=='__main__':
    start=time.monotonic()
    report={}
    for arm in ['neg','pos']:
        cases=[]
        for i in range(24):
            packet=shuffle(rng('cuts-'+arm,i))
            if arm=='pos':
                plant(packet)
            cases.append(trial_cuts(packet,arm+str(i),199))
        report[arm]=cases
        report[arm+'_hits']=sum(c['hit'] for c in cases)
        print(arm,report[arm+'_hits'],flush=True)
    if report['neg_hits']<=2 and report['pos_hits']>=18:
        report['eye']=trial_cuts(eye,'eye',999)
        print(report['eye'])
    report['seconds']=time.monotonic()-start
    (OUT/'cuts.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['seconds'])
