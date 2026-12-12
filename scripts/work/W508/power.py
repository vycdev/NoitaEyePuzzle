"""Fresh packet sensitivity for W508. No Eye statistics."""
from screen import (inputs, rng, plant, scores, test, third_order, save, MODES,
                    Counter, math, avg, time, EPS)
from replay import verify,local

LENGTHS=[98,102,117,101,136,123,118,119,113]


def supply(slots,rows,i):
    r=rng('supply',i)
    req=[sum((len(g[0])+1)//2 for (q,j),g in rows.items() if q==p) for p in range(9)]
    tries=0
    while True:
        tries+=1
        body=[]
        for n in LENGTHS:
            v=[66]
            for _ in range(1,n):
                y=r.randrange(82)
                v.append(y+(y>=v[-1]))
            body.append(v)
        if len(set(sum(body,[])))!=83:
            continue
        panels=[Counter(body[p][t] for _,t in part) for p,part in enumerate(slots)]
        total=sum(panels,Counter())
        groups=[]
        for c,n in zip(panels,req):
            labels=sorted(range(83),key=lambda y:(total[y]-c[y],y))
            a,b=set(labels[:21]),set(labels[-21:])
            if sum(c[y] for y in a)<n or sum(c[y] for y in b)<n:
                break
            groups.append((a,b))
        if len(groups)==9:
            return body,groups,tries


def conditional(slots,rows,i,body,groups,mode):
    r=rng(mode,i)
    packet={}
    for p,(part,(rare,common)) in enumerate(zip(slots,groups)):
        old=body[p]
        orig=[old[t] for q,t in part]
        while True:
            lo,hi=[],[]
            for (q,j),g in rows.items():
                if q!=p or mode=='flat':
                    continue
                a,_,b=third_order(i%4,j)
                n=(len(g[0])+1)//2
                if mode=='scattered':
                    a=r.randrange(3)
                lo.extend(r.sample(g[a],n))
                if mode=='gradient':
                    hi.extend(r.sample(g[b],n))
            chosen=r.sample([k for k,y in enumerate(orig) if y in rare],len(lo))
            chosen+=r.sample([k for k,y in enumerate(orig) if y in common],len(hi))
            used=set(chosen)
            fresh=dict(zip(lo+hi,[orig[k] for k in chosen]))
            rest=[y for k,y in enumerate(orig) if k not in used]
            r.shuffle(rest)
            new=old.copy()
            for loc in part:
                if loc not in fresh:
                    fresh[loc]=rest.pop()
                new[loc[1]]=fresh[loc]
            if any(a==b for a,b in zip(new,new[1:])):
                continue
            assert Counter(new)==Counter(old) and new[0]==66
            assert all(fresh[k] in rare for k in lo) and all(fresh[k] in common for k in hi)
            assert all(new[t]==old[t] for t in range(len(new)) if (p,t) not in fresh)
            packet.update(fresh)
            break
    return packet


def diagnose(rows,x,arm,i):
    v=test(rows,x,arm,i)
    if i<4:
        rec=local(x,[(p,j,g) for (p,j),g in rows.items()])
        verify(rec,arm,i,v)
    s=scores(x)
    votes=[]
    for (p,j),g in rows.items():
        if p>=5:
            a,_,b=third_order(i%4,j)
            den=sum(q==p for q,k in rows)
            votes.append((avg(s[k] for k in g[a])-avg(s[k] for k in g[b]))/den)
    assert len(votes)==6
    oracle=sum(sum(y for j,y in enumerate(votes) if (mask>>j)&1)<=EPS
               for mask in range(64))<=3
    a,b=v['falling']
    pos=v['positive']>=3
    win=v['win']==MODES[i%4]
    sig=v['p']<=.05
    return dict(correct=win,call=v['call'],right_call=win and v['call'],
                train_fall=a,held_fall=b,positive=pos,sig=sig,oracle=oracle,
                through_sig_pos=sig and pos,through_train=sig and pos and a,
                no_train=sig and pos and b,no_sign=sig and a and b,
                no_p=pos and a and b,held=v['delta'][1],true_held=sum(votes)/3)


def summarize(cases):
    n=len(cases)
    report={k:sum(c[k] for c in cases) for k in cases[0]}
    for k in ['held','true_held']:
        report[k]/=n
    p=report['call']/n
    z=1.95996398454
    d=1+z*z/n
    center=(p+z*z/(2*n))/d
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    report.update(n=n,interval=[center-half,center+half])
    return report


if __name__=='__main__':
    start=time.perf_counter()
    x,rows,_=inputs()
    slots=[[k for k in x if k[0]==p] for p in range(9)]
    arms=['positive','random','half','scattered','flat','gradient']
    allcases={a:[] for a in arms}
    draws=0
    for i in range(384):
        body,g,tries=supply(slots,rows,i)
        draws+=tries
        for arm in arms:
            y=(plant(x,rows,arm,i) if arm in arms[:2]
               else conditional(slots,rows,i,body,g,arm))
            allcases[arm].append(diagnose(rows,y,arm,i))
        if i%64==63:
            print(i,draws,time.perf_counter()-start,flush=True)
    result={'draws':draws}
    for arm,cases in allcases.items():
        result[arm]=dict(first=summarize(cases[:24]),rest=summarize(cases[24:]),
                         all=summarize(cases),by_direction=[summarize(cases[j::4]) for j in range(4)],
                         batches=[sum(c['call'] for c in cases[j:j+24]) for j in range(0,384,24)])
        print(arm,result[arm]['first']['call'],result[arm]['all'])
    save('power',result)
    print(time.perf_counter()-start)
