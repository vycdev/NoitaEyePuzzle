"""Simple conditional alternative vs D. Coupled generation with uniform suffix refresh."""
from local import *
from support import trails

def ratio(s,r=None,positive=False,capture=None):
    # Start with a uniform trail (or the supplied path). If its next step
    # returns to an older feasible rank, force the latest instead and replace
    # the remaining suffix by an independent uniform completion.
    if capture is not None: capture.append(s)
    e=Counter(zip(s,s[1:]))
    adj=defaultdict(set)
    for a,b in e: adj[a].add(b)
    path=list(s)
    last={}
    L=Fraction(1)
    events=[]
    for i in range(len(s)-1):
        a,b=path[i:i+2]
        last[a]=i
        if b in last:
            old=[z for z in adj[a] if e[a,z] and z in last]
            if len(old)>1:
                h={}
                for z in old:
                    e[a,z]-=1
                    m=completions(e,s[-1])
                    if m: h[z]=m
                    e[a,z]+=1
                assert b in h
                if len(h)>1:
                    newest=max(h,key=last.get)
                    events.append((i,a,b,newest,sorted(h.items())))
                    if b!=newest:
                        if not positive: return Fraction(0),events
                        b=newest
                        e[a,b]-=1
                        # Construct a single witness cheaply by edge splicing.
                        remain=defaultdict(list)
                        for (v,w),k in e.items():
                            remain[v].extend([w]*k)
                        stack=[b]
                        witness=[]
                        while stack:
                            choices=remain[stack[-1]]
                            if choices: stack.append(choices.pop())
                            else: witness.append(stack.pop())
                        base=witness[::-1]
                        assert base[0]==b and base[-1]==s[-1] and len(base)==len(s)-i-1
                        path[i+1:]=EulerSampler(base).draw(r)
                        e[a,b]+=1
                    L*=Fraction(sum(h.values()),h[newest])
        e[a,b]-=1
    assert not any(e.values())
    if capture is not None: capture[-1]=tuple(path)
    return L,events

def validate_ratio(obs):
    total=0
    witnesses=[[0,1,2,0,2,1,0,3,2,3,1],[0,2,0,1,0,2,0,1,0]]
    for s in obs+witnesses:
        if count(s)>10000: continue
        seqs=list(trails(s))
        table=defaultdict(Counter)
        for t in seqs:
            for i in range(1,len(t)): table[t[:i]][t[i]]+=1
        z=Fraction(0)
        for t in seqs:
            prob=Fraction(1)
            for i in range(1,len(t)):
                h=table[t[:i]]
                old=set(h)&set(t[:i])
                if t[i] in old:
                    if t[i]!=next(u for u in reversed(t[:i]) if u in old):
                        prob=Fraction(0)
                        break
                    prob*=Fraction(sum(h[u] for u in old),sum(h.values()))
                else:
                    prob*=Fraction(h[t[i]],sum(h.values()))
            assert prob*len(seqs)==ratio(t)[0]
            z+=prob
        assert z==1
        total+=len(seqs)
    return total

def describe(sample,target):
    n=len(sample)
    seq=sorted(map(float,sample))
    return dict(mean=statistics.fmean(seq),zeros=sample.count(0),ties=sample.count(target),
                ge=sum(x>=target for x in sample),tail=(1+sum(x>=target for x in sample))/(1+n),
                quantiles=[seq[round((n-1)*j/100)] for j in (0,25,50,75,95,99,100)])

if __name__=='__main__':
    start=time.monotonic()
    x,_,runs=load()
    obs=[x[p][a:b] for p,a,b in runs]
    checked=validate_ratio(obs)
    target=Fraction(1)
    details=[]
    for s,(p,a,b) in zip(obs,runs):
        L,v=ratio(s)
        target*=L
        if v: details.append([names[p],a,v])
    out=dict(checked=checked,target=str(target),value=float(target),details=details)
    print(out,flush=True)
    samplers=list(map(EulerSampler,obs))
    B=4096
    for kind in ['D','F']:
        sample=[]
        for i in range(B):
            r=rng('G.'+kind,i)
            sample.append(math.prod(ratio(o.draw(r),r,kind=='F')[0] for o in samplers))
        out[kind]=describe(sample,target)
        print(out[kind],time.monotonic()-start,flush=True)
    assert min(sample)>0
    margin=math.sqrt(math.log(6/.05)/(2*B))
    bounds={t:.05*t+statistics.fmean(max(0,1-t/float(L)) for L in sample)+margin for t in [1,2,4,8,12,16]}
    out.update(bounds=bounds,margin=margin,seconds=time.monotonic()-start)
    print(bounds)
    (OUT/'likelihood.json').write_text(json.dumps(out,indent=1)+'\n')
