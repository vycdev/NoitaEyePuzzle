"""Interval slopes at original coordinates. Panel-factorized legal reversal test."""
import itertools
from screen import L, json, inputs, EPS, Counter, MODES, avg, time, rng, save, third_order
from transfer import score, shuffle
from replay import physical

layout=list(json.loads(L.read_text())['messages'].values())


def windows(x):
    intervals=[]
    for p,m in enumerate(layout):
        block=[]
        for j,g in enumerate(m['pairs']):
            a,b=g['full_interval']
            loc=[t for t in range(a-1,b-1) if (p,t) in x]
            if len(loc)>1:
                assert loc==list(range(loc[0],loc[-1]+1))
                block.append((j,loc,b-a))
        intervals.append(block)
    return intervals


def sample(arm,i):
    r=rng(arm,i)
    deck=r.sample(range(83),83)
    whole=[]
    for m in layout:
        direction=i%4 if arm=='linear' else r.randrange(4)
        v=[66]
        for j,g in enumerate(m['pairs']):
            a,b=g['full_interval']
            for raw in range(max(a,2),b):
                u=(raw-a+.5)/(b-a)
                if third_order(direction,j)[0]==2:
                    u=1-u
                c=21*(1+11*u)
                n=c+62*(5-4*u)
                while True:
                    y=r.choice(deck[:21] if r.random()*n<c else deck[21:])
                    if y!=v[-1]:
                        v.append(y)
                        break
        assert len(v)==m['body_glyphs']
        whole.append(v)
    return whole


def terms(x,blocks,check=False):
    s=score(x)
    vals=[]
    for p,block in enumerate(blocks):
        num=[]
        ss=[]
        for j,loc,w in block:
            y=[s[p,t] for t in loc]
            z=[(t-avg(loc))/w for t in loc]
            n=len(loc)
            num.append(-2/3*sum(a*b for a,b in zip(z,y)))
            ss.append(sum(a*a for a in z))
            if check:
                raw=sum((b-a)*(y[a]-y[b]) for b in range(n) for a in range(b))
                assert abs(num[-1]-2*raw/(3*w*n))<EPS
                assert abs(ss[-1]-n*(n*n-1)/(12*w*w))<EPS
        vals.append([(j,v/sum(ss),u/sum(ss)) for (j,_,_),v,u in zip(block,num,ss)])
    return vals


def vector(block,flips):
    a=sum(v*s for (j,v,u),s in zip(block,flips) if j%2==0)
    b=sum(v*s for (j,v,u),s in zip(block,flips) if j%2==1)
    return a+b,-a-b,a-b,b-a


def allowable(v,block,b):
    options=[]
    for signs in itertools.product((1,-1),repeat=len(block)):
        trial=v.copy()
        for (_,loc,w),s in zip(block,signs):
            if s<0:
                trial[loc[0]:loc[-1]+1]=[v[t] for t in reversed(loc)]
        if all(a!=c for a,c in zip(trial,trial[1:])):
            options.append(vector(b,signs))
    assert options and options[0]==vector(b,[1]*len(b))
    return options


def choose(vals):
    return next(i for i,v in enumerate(vals) if v>=max(vals)-EPS)


def independently(blocks,vals,whole,obs):
    # Traverse assignments one interval at a time, checking only boundaries.
    def walk(p,k,prev,e,o):
        if p==stop and k==0:
            yield e,o
            return
        if k==len(blocks[p]):
            yield from walk(p+1,0,None,e,o)
            return
        j,loc,w=blocks[p][k]
        v=whole[p]
        left=prev if prev is not None else v[loc[0]-1]
        for sign in (-1,1):
            a,c=(loc[0],loc[-1]) if sign==1 else (loc[-1],loc[0])
            if v[a]==left:
                continue
            end=loc[-1]+1
            follows=k+1<len(blocks[p]) and blocks[p][k+1][1][0]==end
            if not follows and end<len(v) and v[c]==v[end]:
                continue
            z=sign*vals[p][k][1]
            yield from walk(p,k+1,v[c] if follows else None,e+z*(j%2==0),o+z*(j%2))
    stop=5
    def traverse(start):
        nonlocal stop
        stop=5 if start==0 else 9
        yield from walk(start,0,None,0.,0.)
    wins=Counter(choose([(e+o)/5,(-e-o)/5,(e-o)/5,(o-e)/5]) for e,o in traverse(0))
    h=list(traverse(5))
    return sum(c*sum([a+b,-a-b,a-b,b-a][d]/4>=obs-EPS for a,b in h)
               for d,c in wins.items()),sum(wins.values())*len(h)


def exact(x,blocks,whole,retained,check):
    vals=terms(x,blocks,True)
    options=[allowable(v,b,w) for v,b,w in zip(whole,blocks,vals)]
    baseline=[v[0] for v in options]
    train=list(map(avg,zip(*baseline[:5])))
    win=choose(train)
    obs=avg(v[win] for v in baseline[5:])
    wins=Counter(choose([sum(t)/5 for t in zip(*combo)])
                 for combo in itertools.product(*options[:5]))
    held=[list(map(lambda v:sum(v)/4,zip(*combo))) for combo in itertools.product(*options[5:])]
    tail=sum(c*sum(v[d]>=obs-EPS for v in held) for d,c in wins.items())
    n=sum(wins.values())*len(held)
    if check:
        assert (tail,n)==independently(blocks,vals,whole,obs)
    pos=sum(v[win]>EPS for v in baseline[5:])
    details=[]
    for p,v in enumerate(vals):
        old=[(j,z,u) for j,z,u in v if (p,j) in retained]
        details.append(dict(count=len(v),cells=sum(len(g) for j,g,w in blocks[p]),
                            old_weight=sum(u for j,z,u in old),
                            old_contribution=vector(old,[1]*len(old))[win],
                            panel=baseline[p][win],ways=len(options[p])))
    return dict(direction=MODES[win],train=train,held=obs,positive=pos,tail=tail,n=n,
                p=tail/n,passed=pos>=3 and tail*20<=n,wins=dict(wins),panels=details)


if __name__=='__main__':
    start=time.perf_counter()
    x,rows,_=inputs()
    blocks=windows(x)
    report={}
    for arm in ['linear','linear-random']:
        cases=[]
        for i in range(24):
            packet=sample(arm,i)
            y={(p,t):packet[p][t] for p,t in x}
            c=exact(y,blocks,packet,rows,i<4)
            cases.append({k:v for k,v in c.items() if k!='panels'})
        report[arm]=dict(cases=cases,calls=sum(c['passed'] for c in cases),
                         correct=sum(c['passed'] and c['direction']==MODES[i%4]
                                     for i,c in enumerate(cases)))
        print(arm,report[arm]['calls'],report[arm]['correct'],flush=True)
    whole,_,_=physical()
    ranks=sorted(set(sum(whole,[])))
    whole=[[ranks.index(v) for v in body] for body in whole]
    assert all(whole[p][t]==y for (p,t),y in x.items())
    obs=exact(x,blocks,whole,rows,True)
    tail=1
    for i in range(999):
        vals=terms(shuffle(x,whole,'N',i),blocks)
        v=[vector(w,[1]*len(w)) for w in vals]
        d=choose(list(map(avg,zip(*v[:5]))))
        tail+=avg(t[d] for t in v[5:])>=obs['held']-EPS
    obs['N']=tail/1000
    report['obs']=obs
    save('partial',report)
    print(obs,time.perf_counter()-start)
