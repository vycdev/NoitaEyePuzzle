"""W508 training-only frequency tables and slopes."""
from screen import (inputs, design, profiles, summarize, select, fast, EPS, rng,
                    plant, save, MODES, math, avg, Counter, time)
from replay import physical


def score(x,omit=None):
    counts=[Counter(y for (q,t),y in x.items() if q<5 and q!=omit and q!=p)
            for p in range(9)]
    totals=[sum(c.values()) for c in counts]
    return {(p,t):math.log2((totals[p]+83)/(counts[p][y]+1)) for (p,t),y in x.items()}


def slope(y,check):
    n=len(y)
    z=[(i+.5)/n-.5 for i in range(n)]
    v=-2/3*sum(a*b for a,b in zip(z,y))/sum(a*a for a in z)
    if check:
        num=sum((j-i)*(y[i]-y[j]) for j in range(n) for i in range(j))
        den=sum((j-i)**2 for j in range(n) for i in range(j))
        assert abs(v-2*n*num/(3*den))<EPS
    return v


def evaluate(rows,x,omit=None,check=False):
    s=score(x,omit)
    opt=profiles(rows,s)
    design0=design(rows)
    third=fast(design0,opt)
    slopes=[]
    panels={}
    for ((p,j),g),(held,odd,den) in zip(rows.items(),design0):
        v=slope([s[k] for k in sum(g,[])],check)
        slopes.append((held,odd,[v/den,-v/den]))
        panels.setdefault(p,[]).append((j,v))
    scores=[]
    for i,w in enumerate((third,slopes)):
        d,obs=select(w,0)
        m=summarize(rows,[z[0] for z in opt],d)
        signed={p:avg(v*(1 if MODES[d][j%len(MODES[d])]=='F' else -1)
                      for j,v in vals) for p,vals in panels.items()}
        pos=sum(p>=5 and val>EPS for p,val in signed.items()) if i else m['positive']
        if i:
            assert abs(avg(v for p,v in signed.items() if p>=5)-obs)<EPS
        scores.append(dict(win=MODES[d],held=obs,positive=pos,falling=m['falling'],
                           split=m['split'],train=avg(v for p,v in signed.items() if p<5)
                           if i else m['delta'][0]))
    return scores,[third,slopes]


def exact(w,obs,verify):
    train=[x for x in w if not x[0]]
    held=w[len(train):]
    winners=Counter(select(train,k)[0] for k in range(1<<len(train)))
    count=0
    for d,n in winners.items():
        for k in range(1<<len(held)):
            v=sum(z[(k>>j)&1]*(-1 if MODES[d][odd%len(MODES[d])]=='R' else 1)
                  for j,(_,odd,z) in enumerate(held))
            count+=n*(v>=obs-EPS)
    if verify:
        assert count==sum(select(w,k)[1]>=obs-EPS for k in range(1<<len(w)))
    return count/(1<<len(w))


def holm(pair):
    a,b=pair
    return [min(1,max(v,2*min(a,b))) for v in pair]


def passed(v,p):
    return p<=.05 and v['positive']>=3 and all(v['falling'])


def controls(rows,x):
    summary={}
    for arm in ['d-positive','d-random']:
        results=[]
        for i in range(24):
            y=plant(x,rows,arm,i)
            scores,weights=evaluate(rows,y,check=True)
            probs=holm([exact(w,v['held'],i<4) for w,v in zip(weights,scores)])
            results.append([passed(v,p) for v,p in zip(scores,probs)])
        summary[arm]=list(map(sum,zip(*results)))
    return summary


def shuffle(x,whole,arm,i):
    r=rng(arm,i)
    packet={}
    for p,v in enumerate(whole):
        idx=[t for t in range(len(v)) if (p,t) in x]
        if arm=='rename':
            ranks=[y for y in range(83) if y!=66]
            r.shuffle(ranks)
            ranks.insert(66,66)
            packet.update({(p,t):ranks[x[p,t]] for t in idx})
            continue
        vals=[v[t] for t in idx]
        trial=v.copy()
        while True:
            r.shuffle(vals)
            for t,y in zip(idx,vals):
                trial[t]=y
            if all(a!=b for a,b in zip(trial,trial[1:])):
                break
        assert Counter(trial)==Counter(v) and trial[:24]==v[:24]
        packet.update({(p,t):trial[t] for t in idx})
    return packet


if __name__=='__main__':
    start=time.perf_counter()
    _,rows,_=inputs()
    whole,u,_=physical()
    ranks=sorted(set(sum(whole,[])))
    x={k:ranks.index(y) for k,y in u.items()}
    whole=[[ranks.index(y) for y in v] for v in whole]
    assert ranks[66]==66 and x==inputs()[0]
    report=controls(rows,x)
    obs,ws=evaluate(rows,x,check=True)
    report['obs']=obs
    report['drop']=[evaluate(rows,x,p,True)[0] for p in range(5)]
    refs={'flip':[exact(w,m['held'],True) for w,m in zip(ws,obs)]}
    for arm,n in [('N',999),('rename',1999)]:
        tail=[1,1]
        for i in range(n):
            packet=shuffle(x,whole,arm,i)
            cases,_=evaluate(rows,packet,check=i<3)
            for j in range(2):
                tail[j]+=cases[j]['held']>=obs[j]['held']-EPS
        refs[arm]=[v/(n+1) for v in tail]
    report['raw']=refs
    report['holm']={arm:holm(v) for arm,v in refs.items()}
    save('transfer',report)
    for k,v in report.items():
        print(k,[[m['win'],round(m['held'],4)] for pair in v for m in pair] if k=='drop' else v)
    print(time.perf_counter()-start)
