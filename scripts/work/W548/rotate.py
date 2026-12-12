"""Cross-panel first-vs-last test with every panel serving once as target."""
from screen import *
from single import rename, timings

def index(sets):
    panels={}
    for i,names in enumerate(sets):
        for p in combinations(sorted(names),2):
            panels.setdefault(p,[]).append(i)
    return [(u,v,idx) for (u,v),idx in panels.items() if len(idx)>1]

def fast(x,sets,idx):
    table=timings(x,sets)
    rows=[[0,0,0] for _ in x]
    by_support=[[0,0,0] for _ in x]
    for u,v,ids in idx:
        vote=sum(1 if table[i][0][u]<table[i][0][v] else -1 for i in ids)
        for i in ids:
            a,b=table[i]
            if a[u]==b[u] and a[v]==b[v]: continue
            first=1 if a[u]<a[v] else -1
            rest=vote-first
            if rest==0: continue
            guess=1 if rest>0 else -1
            for row in (rows[i],by_support[len(ids)-1]):
                row[0]+=1
                row[1]+=guess*first
                row[2]+=guess if b[u]<b[v] else -guess
    return rows,by_support

def slow(x,fixed):
    # Rebuild each train set with the test panel absent.
    rows=[]
    support=[[0,0,0] for _ in x]
    valid=[]
    for w,m in zip(x,fixed):
        valid.append(set(w)-set(w[j] for j in m))
    for i,w in enumerate(x):
        n=f=l=0
        counts=Counter(w)
        for u,v in combinations(sorted(valid[i]),2):
            if counts[u]+counts[v]<3: continue
            votes=[]
            for j,s in enumerate(valid):
                if i!=j and u in s and v in s:
                    votes.append(u if x[j].index(u)<x[j].index(v) else v)
            if votes.count(u)==votes.count(v): continue
            pred=max((u,v),key=votes.count)
            a=1 if next(k for k in w if k==u or k==v)==pred else -1
            b=-1 if next(k for k in reversed(w) if k==u or k==v)==pred else 1
            n+=1
            f+=a
            l+=b
            r=support[len(votes)]
            r[0]+=1
            r[1]+=a
            r[2]+=b
        rows.append([n,f,l])
    return rows,support

def trial(x,fixed,sets,idx,key,m):
    observed=fast(x,sets,idx)
    assert observed==slow(x,fixed)
    n,f,d=totals((None,observed[0]))
    plan=setup(x,fixed)
    laws={}
    for law in ('N','label'):
        hits=[0,0]
        sizes=[]
        for j in range(m):
            g=rng(f'rotate-{key}-{law}',j)
            w=draw(plan,g) if law=='N' else rename(x,sets,g)
            r=fast(w,sets,idx)
            if j<3 or key=='eye': assert r==slow(w,fixed)
            z,a,b=totals((None,r[0]))
            sizes.append(z)
            hits[0]+=not z or a*n>=f*z
            hits[1]+=not z or b*n>=d*z
        laws[law]=dict(hits=hits,sizes=[min(sizes),sorted(sizes)[m//2],max(sizes)])
    p=[(max(r['hits'][i] for r in laws.values())+1)/(m+1) for i in range(2)]
    adj=[min(1,max(8*min(p),7*v)) for v in p]
    return dict(observed=observed,totals=[n,f,d],laws=laws,holm=adj,call=n>0 and min(f,d)>0 and max(adj)<=.05)

def control(x,fixed,sets,arm,i):
    g=rng('rotate-'+arm,i)
    y=draw(setup(x,fixed),g)
    if arm!='independent': priority=g.sample(range(83),83)
    for k,(w,s,m) in enumerate(zip(y,sets,fixed)):
        if arm=='independent': priority=g.sample(range(83),83)
        names=[v for v in priority if v in s]
        ref=w if arm!='last' else w[::-1]
        seq=sorted(s,key=ref.index)
        if arm=='last': seq.reverse()
        mapping=dict(zip(seq,names))
        y[k]=[mapping.get(v,v) for v in w]
        assert all(y[k][j]==x[k][j] for j in m)
        assert all(a!=b for a,b in zip(y[k],y[k][1:]))
        visits=list(dict.fromkeys(v for v in (reversed(y[k]) if arm=='last' else y[k]) if v in s))
        assert visits==(names[::-1] if arm=='last' else names)
    return y

def run():
    t=time.monotonic()
    x,fixed=load()
    sets=list(map(set,eligible(x,fixed)))
    idx=index(sets)
    out=dict(eye=trial(x,fixed,sets,idx,'eye',999))
    print(out,flush=True)
    for arm in ['common','independent','last']:
        cases=[]
        for i in range(24):
            y=control(x,fixed,sets,arm,i)
            cases.append(trial(y,fixed,sets,idx,f'{arm}-{i}',199))
        out[arm]=cases
        print(arm,sum(c['call'] for c in cases),flush=True)
    out['seconds']=time.monotonic()-t
    (OUT/'rotate.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'])

if __name__=='__main__': run()
