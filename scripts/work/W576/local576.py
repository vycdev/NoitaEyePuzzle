"""Mechanism-specific sensitivity for eligible returns only."""
from census576 import *
sys.path.insert(0,"scripts/work/W550")
from local import completions
from statistics import fmean

def suffix(e,start,root,r):
    adj=defaultdict(list)
    for (a,b),m in e.items():
        adj[a].extend([b]*m)
    stack=[start]
    rev=[]
    while stack:
        moves=adj[stack[-1]]
        if moves:stack.append(moves.pop())
        else:rev.append(stack.pop())
    word=rev[::-1]
    assert word[0]==start and word[-1]==root and len(word)==sum(e.values())+1
    return old.EulerSampler(word).draw(r)

class Local:
    def __init__(self,s,end):
        self.eligible={a for a,n in Counter(s).items() if n==2 and a!=end}
        self.e=Counter(zip(s,s[1:]))
        self.to=defaultdict(set)
        for a,b in self.e:
            if b in self.eligible:self.to[a].add(b)
        self.multi={a:v for a,v in self.to.items() if len(v)>1}

    def trace(self,trial,r=None):
        path=list(trial)
        if not self.multi:return tuple(path),Fraction(1),[]
        e=self.e.copy()
        live={}
        L=Fraction(1)
        log=[]
        for i in range(len(path)-1):
            a,b=path[i:i+2]
            if a in self.eligible:
                if a in live:del live[a]
                else:live[a]=i
            if b in live and a in self.multi:
                weights={}
                for v in self.multi[a]&live.keys():
                    if v==b or not e[a,v]:continue
                    e[a,v]-=1
                    m=completions(e,trial[-1])
                    if m:weights[v]=m
                    e[a,v]+=1
                if weights:
                    e[a,b]-=1
                    weights[b]=completions(e,trial[-1])
                    assert weights[b]>0
                    e[a,b]+=1
                    top=max(weights,key=live.get)
                    log.append((i,a,b,top,sorted(weights.items())))
                    if b!=top:
                        if r is None:L=Fraction(0)
                        else:
                            b=top
                            e[a,b]-=1
                            path[i+1:]=suffix(e,b,trial[-1],r)
                            e[a,b]+=1
                    L*=Fraction(sum(weights.values()),weights[top])
            e[a,b]-=1
        assert not any(e.values()) and path[-1]==trial[-1]
        return tuple(path),L,log

def verify():
    events=trials=0
    for i in range(160):
        g=rng('local_short',i)
        s=[0]
        for j in range(6+i%8):
            s.append(g.choice([v for v in range(4+i%5) if v!=s[-1]]))
        end=g.choice([None,None,s[0]])
        model=Local(s,end)
        paths=list(support.trails(s))
        options=defaultdict(Counter)
        for t in paths:
            for j in range(1,len(t)):options[t[:j]][t[j]]+=1
        total=0
        for t in paths:
            p=Fraction(1)
            for j in range(1,len(t)):
                h=options[t[:j]]
                active=[a for a in t[:j] if t.count(a)==2 and a!=end and t[:j].count(a)==1 and a in h]
                if t[j] in active:
                    p*=Fraction(sum(h[a] for a in active) if t[j]==active[-1] else 0,sum(h.values()))
                else:p*=Fraction(h[t[j]],sum(h.values()))
            seq,L,log=model.trace(t)
            assert p*len(paths)==L and seq==t
            forced,v,_=model.trace(t,g)
            assert forced in paths and v==model.trace(forced)[1]>0
            total+=p
            events+=len(log)
            trials+=1
        assert total==1
    assert events
    return dict(events=events,trails=trials)

def analyze(seq,ends,bank,i,cut=None):
    g=Graph(seq,ends)
    local=[Local(s,end) for s,end in zip(seq,ends)]
    refs=sorted((ratio((a,b)) for a,b,k in bank['hist'] for _ in range(k)),reverse=True)
    threshold=refs[(len(refs)+1)//20-1]
    mean=sum(refs)/len(refs)
    B=1024
    stats=[]
    for j in range(B):
        u=g.draw(rng('Dlocal.'+str(i),j))
        r=rng('Flocal.'+str(i),j)
        L=Fraction(1)
        v=[]
        exposed=latest=0
        for m,t in zip(local,u):
            _,w,log=m.trace(t)
            exposed+=len(log)
            latest+=sum(a==b for _,_,a,b,_ in log)
            if w:
                alt=t
            else:
                alt,w,_=m.trace(t,r)
                assert m.trace(alt)[1]==w>0
                assert Counter(zip(alt,alt[1:]))==m.e
            L*=w
            v.append(alt)
        a=ratio(g.count(u,j<4))
        b=ratio(g.count(v,j<4))
        stats.append((a,b,exposed,latest,float(L)))
    d,f,ex,ok,ll=zip(*stats)
    tv=sum(x!=y for x,y in zip(ex,ok))/B
    margin=math.sqrt(math.log(25*6/.01)/(2*B))
    bounds=[.05+tv]+[.05*t+fmean(max(0,1-t/z) for z in ll) for t in (1,2,4,8,16)]
    out=dict(d_mean=float(sum(d)/B),f_mean=float(sum(f)/B),contested=sum(ex),latest=sum(ok),
             zero=ex.count(0),tv=tv,bounds=bounds,margin=margin,upper=min(1,min(bounds)+margin),
             thresholds=[str(threshold),str(mean)],positive=sum(b>a for a,b,*_ in stats),
             negative=sum(b<a for a,b,*_ in stats))
    for arm,values in [('D',d),('F',f)]:
        out[arm]=sum(t>max(threshold,mean) for t in values)
        if cut is not None:out['exact'+arm]=sum(t>=cut for t in values)
    if cut is not None:
        logs=[m.trace(t) for m,t in zip(local,seq)]
        out['L']=str(math.prod(z[1] for z in logs))
        out['choices']=[(j,z[2]) for j,z in enumerate(logs) if z[2]]
    return out

if __name__=='__main__':
    start=time.monotonic()
    out={'checks':verify()}
    print(out,flush=True)
    x,_,runs=old.load()
    ends=[e for _,e in rows()]
    draw=old.n_sampler(x,runs)
    banks=json.loads((OUT/'controls.json').read_text())['sparseneg']
    sparse=[]
    for i,bank in enumerate(banks):
        z=analyze(draw(rng('N',i)),ends,bank,i)
        sparse.append(z)
        print(i,z['D'],z['F'],z['upper'],time.monotonic()-start,flush=True)
    out['sparse']=sparse
    bank=json.loads((OUT/'eye.json').read_text())
    cutoff=Fraction(json.loads((OUT/'exact.json').read_text())['eye']['cut'])
    out['eye']=analyze(packet(x,runs),ends,bank,24,cutoff)
    print(out['eye'])
    out['seconds']=time.monotonic()-start
    save('local',out)
