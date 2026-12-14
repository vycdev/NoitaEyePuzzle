"""Index contained windows by first-occurrence code. Coordinates use payload offsets."""
from source import *
from itertools import product

def windows(x):
    return [(p,s,row[s:],code(row[s:])) for p,row in enumerate(x) for s in range(len(row))]

def local(t,win):
    c=code(t)
    h=Counter()
    best=-1
    for p,s,v,u in win:
        if len(v)<len(t):continue
        k=next((i for i,y in enumerate(c) if u[i]!=y),len(t))
        h[k]+=1
        if k>best:best=k;loc=[]
        if k==best:loc.append((p,s))
    return dict(hist=h,best=best,first=loc[0],ties=len(loc)),loc if best==len(t) else []

def join(t,u,x,l,r):
    c=code(t+u)
    return [(p,s,q,j) for (p,s),(q,j) in product(l,r)
            if p!=q and code(x[p][s:s+len(t)]+x[q][j:j+len(u)])==c]

def controls(arm,ps,seq,x):
    valid=[(i,j) for i,j in ps if all(all(a!=b for a,b in zip(seq[k],seq[k][1:])) for k in (i,j))]
    out=[]
    for n in range(1,25):
        r=rng('plant-'+arm,n)
        i,j=r.choice(valid)
        a,b=seq[i],seq[j]
        p,q=r.sample(range(9),2)
        def offset(row,t,k):
            size=len(row)-len(t)
            return [0,r.randrange(1,size),size][k%3]
        s,z=offset(x[p],a,n),offset(x[q],b,n//3)
        common=r.choice(sorted(set(a)&set(b)))
        keys=sorted(set(a+b))
        while True:
            ranks=r.sample(range(83),len(keys)+1)
            key=dict(zip(keys,ranks))
            good=list(x)
            good[p]=x[p][:s]+bytes(map(key.get,a))+x[p][s+len(a):]
            good[q]=x[q][:z]+bytes(map(key.get,b))+x[q][z+len(b):]
            bad=list(good)
            key[common]=ranks[-1]
            bad[q]=x[q][:z]+bytes(map(key.get,b))+x[q][z+len(b):]
            if legal(good[p]) and legal(good[q]) and legal(bad[q]):break
        for y,expect in [(good,True),(bad,False)]:
            w=windows(y)
            l,m=[local(t,w)[1] for t in (a,b)]
            assert (p,s) in l and (q,z) in m
            assert ((p,s,q,z) in join(a,b,y,l,m))==expect
            left=y[p][s:s+len(a)]
            right=y[q][z:z+len(b)]
            assert (pair(a+b,left+right)[0]==len(a+b))==expect
            assert inverse(a,b,left,right)==expect
        out.append([i,j,p,s,q,z,common,b.count(common)])
    return out

def inverse(a,b,x,y):
    # Local validity checked separately. Compare the merged rank->token relation.
    d=dict(zip(x,a))
    for k,t in zip(y,b):
        if d.setdefault(k,t)!=t:return False
    return len(d)==len(set(d.values()))

def count(ps,seq,x):
    index=defaultdict(list)
    for p,s,v,c in windows(x):
        index[c[:12]].append((p,s,c))
    acc={i:[(p,s) for p,s,w in index[c[:12]] if w.startswith(c)] for i,t in seq.items() for c in [code(t)]}
    return sum(len(join(seq[i],seq[j],x,acc[i],acc[j])) for i,j in ps if acc[i] and acc[j])

def nulls(ps,lines,x,obs):
    if not obs:return [1,1]
    result=[]
    for arm in ['N','text']:
        h=Counter()
        for k in range(1,1000):
            if arm=='N':
                r=rng(arm,k)
                y=[]
                for row in x:
                    v=list(row)
                    while True:
                        r.shuffle(v)
                        if legal(v):break
                    y.append(bytes(v))
            else:y=x
            seq={i:''.join(v) for i,v in encode(lines,k if arm=='text' else 0).items()}
            h[count(ps,seq,y)]+=1
        result.append(dict(hist=h,p=(1+sum(v for k,v in h.items() if k>=obs))/1000))
    return result

def run():
    start=time.perf_counter()
    arms,lines,_,_=roster()
    if not lines:return
    pat=encode(lines)
    seq={i:''.join(v) for i,v in pat.items()}
    x,chart,heads,_=physical()
    w=windows(x)
    stats,full={},{}
    for i,t in seq.items():stats[i],full[i]=local(t,w)
    save('local',stats)
    report=dict(panels=PANELS,payloads=list(map(len,x)),chart=chart,heads=heads)
    for arm,ps in arms.items():
        plants=controls(arm,ps,seq,x)
        hits=[]
        totals=Counter()
        for i,j in ps:
            a,b=seq[i],seq[j]
            n=sum((len(v)-len(a)+1)*(len(u)-len(b)+1) for p,v in enumerate(x) for q,u in enumerate(x) if p!=q)
            totals['menu']+=n
            totals['pairsWithEqualSeam']+=any(pat[k][0][-1]==pat[k][1][0] for k in (i,j))
            totals['localProduct']+=sum(p!=q for (p,_),(q,_) in product(full[i],full[j]))
            hits.extend((i,j,*v) for v in join(a,b,x,full[i],full[j]))
        sides=[]
        for side in range(2):
            ids=sorted({p[side] for p in ps})
            hist=sum((Counter(stats[i]['hist']) for i in ids),Counter())
            best=max(hist)
            i=next(i for i in ids if stats[i]['best']==best)
            p,s=stats[i]['first']
            k,h=pair(seq[i],x[p][s:])
            assert k==best
            sides.append(dict(unique=len(ids),lengths=Counter(len(seq[i]) for i in ids),
                starts=sum(hist.values()),hist=hist,full=[(i,v) for i in ids for v in full[i]],
                best=best,witness=[i,PANELS[p],s,h,k]))
        assert count(ps,seq,x)==len(hits)
        report[arm]=dict(totals=totals,sides=sides,plants=plants,hits=hits,nulls=nulls(ps,lines,x,len(hits)))
        print(arm,totals,len(hits),[(s['starts'],s['best'],len(s['full']),s['witness']) for s in sides])
    report['seconds']=time.perf_counter()-start
    save('primary',report)
    print(report['seconds'])
if __name__=='__main__':run()
