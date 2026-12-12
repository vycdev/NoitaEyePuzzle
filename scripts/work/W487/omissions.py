"""Finite conditional sensitivity curve with run histograms fixed."""
from distributed import restore
from screen import *

def draw(w,d,rule,pct,R):
    if len(w)<=2:
        return w,0
    for attempt in range(1,1001):
        a=[w[0]]
        left=list(w[1:-1])
        while left:
            valid=[x for x in left if x!=a[-1]]
            if not valid:
                break
            if len(a)>1:
                z=ZERO[a[-2]][d] and R.randrange(100)>=pct
                target=rule[a[-1]][z]
                valid=[x for x in valid if DIG[x][1]==target] or valid
            x=R.choice(valid)
            a.append(x)
            left.remove(x)
        if not left and a[-1]!=w[-1]:
            return tuple(a+[w[-1]]),attempt
    raise RuntimeError('capped')

def packet(chart,runs,i,pct):
    R=rng('omissions-chart',i)
    rule={m:R.sample(range(5),2) for m in chart}
    R=rng(f'omissions-{pct}-source',i)
    rr=[]
    attempts=[]
    hits=Counter()
    for j,a,w in runs:
        v,k=draw(w,i%3,rule,pct,R)
        attempts.append(k)
        assert Counter(w)==Counter(v) and w[0]==v[0] and w[-1]==v[-1]
        assert all(x!=y for x,y in zip(v,v[1:]))
        u=walk(v,R)
        assert edges(u)==edges(v)
        rr.append((j,a,restore(u,v)))
        for x,m,t in zip(v,v[1:],v[2:]):
            z=int(x//[25,5,1][i%3]%5==0)
            hits[z,'n']+=1
            hits[z,'hit']+=t//5%5==rule[m][z]
    return rr,{m:r[1] for m,r in rule.items()},max(attempts),[[hits[z,'hit'],hits[z,'n']] for z in range(2)]

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    rows={}
    for pct in [0,25,50,100]:
        rows[pct]=[]
        for i in range(24):
            rr,target,attempts,hits=packet(chart,runs,i,pct)
            result=evaluate(rr,target,i,f'omissions-{pct}')
            result.update(attempts=attempts,hits=hits)
            rows[pct].append(result)
        print(pct,sum(a['detected'] for a in rows[pct]),sum(a['passed'] for a in rows[pct]),flush=True)
    (OUT/'omissions.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start),indent=2)+'\n')
