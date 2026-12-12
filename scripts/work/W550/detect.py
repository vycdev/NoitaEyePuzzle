"""Fresh calibration of a fixed cutoff for F vs D on these graphs."""
from likelihood import *
from support import count

def cp_upper(k,n,alpha=.005):
    if k==n: return 1.
    # Invert P_p[X<=k] = alpha by downward recursion from the last term.
    logc=math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1)
    lo,hi=k/n,1.
    for _ in range(55):
        p=(lo+hi)/2
        f=math.exp(logc+k*math.log(p)+(n-k)*math.log1p(-p))
        total=f
        for j in range(k,0,-1):
            f*=j/(n-j+1)*(1-p)/p
            total+=f
        if total>alpha: lo=p
        else: hi=p
    return hi

def replay_ratio(s,size):
    # Explicit normalized branch probabilities, including transitions to new ranks.
    e=Counter(zip(s,s[1:]))
    f=Fraction(1)
    initial=size
    for i in range(len(s)-1):
        h=weights(e,s[i],s[-1],size)
        nxt=s[i+1]
        previous=s[:i+1]
        if nxt in previous:
            newest=next(a for a in reversed(previous) if a in h)
            f*=Fraction(sum(h[a] for a in h if a in previous),size) if nxt==newest else 0
        else:
            f*=Fraction(h[nxt],size)
        size=h[nxt]
        e[s[i],nxt]-=1
    assert size==1
    return initial*f

if __name__=='__main__':
    start=time.monotonic()
    x,_,runs=load()
    obs=[x[p][a:b] for p,a,b in runs]
    sizes=list(map(count,obs))
    samplers=list(map(EulerSampler,obs))
    B=8192
    res=dict(draws=B,threshold=8,replays=0)
    for kind in ['D','F']:
        hits=0
        for i in range(B):
            r=rng('I.'+kind,i)
            capture=[] if i<24 else None
            L=math.prod(ratio(o.draw(r),r,kind=='F',capture)[0] for o in samplers)
            if capture is not None:
                for s,t in zip(obs,capture):
                    assert s[0]==t[0] and s[-1]==t[-1]
                    assert Counter(zip(s,s[1:]))==Counter(zip(t,t[1:]))
                assert math.prod(replay_ratio(t,k) for t,k in zip(capture,sizes))==L
                res['replays']+=1
            hits+=int(L>=8)
        res[kind]=dict(hits=hits,rate=hits/B)
        if kind=='D': res[kind]['upper']=cp_upper(hits,B)
        else: res[kind]['lower']=1-cp_upper(B-hits,B)
        print(res[kind],time.monotonic()-start,flush=True)
    res.update(seconds=time.monotonic()-start)
    (OUT/'detect.json').write_text(json.dumps(res,indent=1)+'\n')
