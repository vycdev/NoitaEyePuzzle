"""Cross-panel collision contrasts under row reflection."""
from screen import inputs, rng, save, MODES, avg, Counter, time, EPS, third_order, select
from replay import physical
from transfer import shuffle
from itertools import combinations
from power import LENGTHS


def synth(x,rows,arm,i):
    r=rng(arm,i)
    deck=r.sample(range(83),83)
    limit={}
    for (p,j),parts in rows.items():
        sizes=[83,24,6]
        if 'random' in arm:
            r.shuffle(sizes)
        for h,n in zip(third_order(i%4,j),sizes):
            for k in parts[h]:
                limit[k]=n
    data={}
    for p,n in enumerate(LENGTHS):
        prev=66
        for t in range(1,n):
            while True:
                val=deck[r.randrange(limit.get((p,t),83))]
                if val!=prev:
                    break
            if (p,t) in x:
                data[p,t]=val
            prev=val
    return data


def kernel(x,rows,check=False):
    keys=list(rows)
    sizes=Counter(p for p,j in keys)
    pairs=[]
    coeff=[0.]*len(keys)
    for i,k in enumerate(keys):
        p,j=k
        for m in range(i):
            q,l=keys[m]
            if p==q or (p<5)!=(q<5):
                continue
            def match(a,b):
                u=rows[k][a]
                v=rows[keys[m]][b]
                hist=Counter(x[key] for key in u)
                c=sum(hist[x[key]] for key in v)
                if check:
                    assert c==sum(x[h]==x[g] for h in u for g in v)
                return c/(len(u)*len(v))
            table={(a,b):match(a,b) for a,b in [(0,0),(2,2),(0,2),(2,0),(1,1)]}
            factor=sizes[p]*sizes[q]
            pairs.append((i,m,p,q,table,factor))
            # D(++), D(+-) determine D(-+), D(--) by antisymmetry.
            den=2*factor*(6 if p<5 else 3)
            same=table[2,2]-table[0,0]
            opposite=table[2,0]-table[0,2]
            coeff[i]+=(same+opposite)/den
            coeff[m]+=(same-opposite)/den
    w=[(p>=5,j%2,[v,-v]) for (p,j),v in zip(keys,coeff)]
    return pairs,w


def direct(pairs,keys,d,mask):
    orders=[third_order(d,j)[::-1] if mask>>i&1 else third_order(d,j)
            for i,(p,j) in enumerate(keys)]
    profiles={p:[0.]*3 for p,j in keys}
    for i,m,p,q,table,factor in pairs:
        for h,(a,b) in enumerate(zip(orders[i],orders[m])):
            z=table[a,b]/factor/(3 if p<5 else 2)
            profiles[p][h]+=z
            profiles[q][h]+=z
    groups=[list(map(avg,zip(*(v for p,v in profiles.items() if (p>=5)==held))))
            for held in (False,True)]
    delta=[v[2]-v[0] for v in groups]
    return dict(direction=MODES[d],split=groups,delta=delta,
                rising=[a+EPS<b and b+EPS<c for a,b,c in groups],
                positive=sum(v[2]-v[0]>EPS for p,v in profiles.items() if p>=5))


def flips(x,rows,full=False):
    pairs,w=kernel(x,rows,True)
    d,obs=select(w,0)
    v=direct(pairs,list(rows),d,0)
    assert abs(v['delta'][1]-obs)<EPS
    tail=0
    for mask in range(1<<len(rows)):
        j,t=select(w,mask)
        if full or mask<4:
            scores=[direct(pairs,list(rows),a,mask)['delta'] for a in range(4)]
            idx=next(a for a,s in enumerate(scores) if s[0]>=max(z[0] for z in scores)-EPS)
            assert j==idx and abs(t-scores[j][1])<EPS
        tail+=t>=obs-EPS
    v['p']=tail/(1<<len(rows))
    v['pass']=all(v['rising']) and v['positive']>=3 and v['p']<=.05
    return v


if __name__=='__main__':
    start=time.perf_counter()
    x,rows,_=inputs()
    report={}
    for arm in ['diversity','diversity-random']:
        cases=[flips(synth(x,rows,arm,i),rows) for i in range(24)]
        report[arm]=dict(calls=sum(c['pass'] for c in cases),
                         correct=sum(c['pass'] and c['direction']==MODES[i%4]
                                     for i,c in enumerate(cases)),cases=cases)
        print(arm,report[arm]['calls'],report[arm]['correct'])
    obs=flips(x,rows,True)
    whole,_,_=physical()
    ranks=sorted(set(sum(whole,[])))
    whole=[[ranks.index(v) for v in body] for body in whole]
    assert all(whole[p][t]==y for (p,t),y in x.items())
    tail=1
    for i in range(999):
        y=shuffle(x,whole,'N',i)
        _,w=kernel(y,rows)
        tail+=select(w,0)[1]>=obs['delta'][1]-EPS
    obs['N']=tail/1000
    report['obs']=obs
    save('diversity',report)
    print(obs,time.perf_counter()-start)
