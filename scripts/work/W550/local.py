"""Local most-recent feasible returns under exactly fixed transitions."""
from main import *
from support import count, det, trails
from double import fastN, roles, poly

def completions(edges,root):
    # Every candidate is a prefix, so balance is automatic.
    # Root reachability is necessary and sufficient for an in-tree.
    out=defaultdict(Counter)
    inward=defaultdict(set)
    fac=1
    nodes=set()
    for (a,b),m in edges.items():
        if m:
            out[a][b]=m
            inward[b].add(a)
            nodes.update([a,b])
            fac*=math.factorial(m)
    seen={root}
    q=[root]
    while q:
        for i in inward[q.pop()]:
            if i not in seen:
                q.append(i)
                seen.add(i)
    if nodes-seen: return 0
    d={i:sum(v.values()) for i,v in out.items()}
    mult=math.prod(math.factorial(m-(a!=root)) for a,m in d.items())
    # In a last-exit tree every one-destination non-root must go there.
    # Contract these forced paths, retaining their edge multiplicities.
    branch=sorted(i for i in out if i!=root and len(out[i])>1)
    forced={i:next(iter(v)) for i,v in out.items() if i!=root and len(v)==1}
    mult*=math.prod(d[a] for a in forced)
    mat=[]
    for a in branch:
        row=Counter()
        for b,m in out[a].items():
            while b in forced: b=forced[b]
            row[b]+=m
        mat.append([d[a]*(a==b)-row[b] for b in branch])
    num=det(mat)*mult
    assert num%fac==0
    return num//fac

def weights(e,v,root,size):
    options=sorted(w for a,w in e if a==v and e[a,w])
    if len(options)==1:
        return {options[0]:size}
    h={}
    for w in options:
        e[v,w]-=1
        k=completions(e,root)
        e[v,w]+=1
        if k: h[w]=k
    assert sum(h.values())==size
    return h

def validate(runs):
    checks=0
    for s in runs:
        table=defaultdict(Counter)
        for t in trails(s):
            for i in range(1,len(t)): table[t[:i]][t[i]]+=1
        for seq,h in table.items():
            e=Counter(zip(s,s[1:]))-Counter(zip(seq,seq[1:]))
            assert h==weights(e,seq[-1],s[-1],sum(h.values()))
            checks+=1
    return checks

def generate(s,arm,r,size):
    e=Counter(zip(s,s[1:]))
    path=[s[0]]
    last={s[0]:0}
    audit=[0,0,0.,0]
    while len(path)<len(s):
        v=path[-1]
        h=weights(e,v,s[-1],size)
        old=[a for a in h if a in last]
        if arm=='eye': w=s[len(path)]
        else:
            k=r.randrange(size)
            for w,m in h.items():
                k-=m
                if k<0: break
        if len(old)>=2:
            audit[3]+=1
            if w in old:
                newest=max(old,key=last.get)
                if arm=='pos': w=newest
                audit[0]+=1
                audit[1]+=int(w==newest)
                audit[2]+=h[newest]/sum(h[a] for a in old)
        size=h[w]
        e[v,w]-=1
        last[w]=len(path)
        path.append(w)
    assert size==1 and not any(e.values()) and path[-1]==s[-1]
    return tuple(path),audit

def assess(x,runs,arm,i,sizes):
    r=rng('F.'+arm,i)
    y=[m[:] for m in x]
    log=[]
    orig=[]
    after=[]
    for (p,a,b),size in zip(runs,sizes):
        s,t=generate(x[p][a:b],arm,r,size)
        y[p][a:b]=s
        log.append(t)
        orig.append(s)
        after.append(x[p][b] if b<len(x[p]) else None)
    assert legal(y)
    assert all(Counter(zip(a,a[1:]))==Counter(zip(b,b[1:])) for a,b in zip(x,y))
    out=dict(choices=list(map(sum,zip(*log))))
    if arm=='eye':
        out.update(local=log)
        return out
    def stats(seqs):
        totals=[0,0,0,0]
        widths=[]
        for s,adj in zip(seqs,after):
            n,c=quad(s)
            assert (n,c)==sweep(s)
            j,k,w=roles(s,adj)
            totals[0]+=n
            totals[1]+=c
            totals[2]+=j
            totals[3]+=k
            widths.extend(w)
        return totals,widths
    (n,c,u,v),w=stats(orig)
    h=poly(w)
    expected=score((len(h)-1)/2,u+v-(len(h)-1)/2)
    a=out['all']=dict(nc=[n,c],S=score(n,c))
    b=out['two']=dict(nc=[u,v],S=score(u,v),role=dict(p=sum(h[u:])/sum(h),delta=score(u,v)-expected))
    samplers=[EulerSampler(s) for s in orig]
    gen=fastN(y,runs)
    for kind in ['N','D']:
        allscores=[]
        twoscores=[]
        for j in range(199):
            r=rng(f'F.{arm}.{i}.{kind}',j)
            paths=gen(r) if kind=='N' else [tuple(o.draw(r)) for o in samplers]
            (n,c,u,v),_=stats(paths)
            allscores.append(score(n,c))
            twoscores.append(score(u,v))
        a[kind]=infer(a['S'],allscores)
        b[kind]=infer(b['S'],twoscores)
    a['call']=decision([a['N'],a['D']])
    vec=[b[t] for t in ('N','D','role')]
    b['call']=all(z['delta']>0 for z in vec) and all(t<=.05/j for t,j in zip(sorted(z['p'] for z in vec),(3,2,1)))
    return out

if __name__=='__main__':
    start=time.monotonic()
    x,_,runs=load()
    obs=[x[p][a:b] for p,a,b in runs]
    sizes=list(map(count,obs))
    out=dict(checks=validate([s for s,k in zip(obs,sizes) if k<1000]),
             eye=assess(x,runs,'eye',0,sizes))
    print(out,flush=True)
    for arm in ['pos','neg']:
        out[arm]=[assess(x,runs,arm,i,sizes) for i in range(24)]
        print(arm,Counter((z['all']['call'],z['two']['call']) for z in out[arm]),flush=True)
        out['seconds']=time.monotonic()-start
        (OUT/'local.json').write_text(json.dumps(out,indent=1)+'\n')
