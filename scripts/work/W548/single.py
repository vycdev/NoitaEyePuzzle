"""Follow-up 2, permitting singleton teachers, preserving both masks."""
from screen import *

def timings(x,sets):
    result=[]
    for w,names in zip(x,sets):
        a,b={},{}
        for j,v in enumerate(w):
            if v in names:
                a.setdefault(v,j)
                b[v]=j
        result.append((a,b))
    return result

def predictions(table,train=TRAIN):
    counts=Counter()
    for i in train:
        a,_=table[i]
        counts.update(combinations(a,2))
    winners={(u,v) for (u,v),n in counts.items() if n+counts[v,u]>=2 and n>counts[v,u]}
    rows=[]
    for i in TEST:
        a,b=table[i]
        n=f=l=0
        for u,v in combinations(a,2):
            if a[u]==b[u] and a[v]==b[v]: continue
            z=((u,v) in winners)-((v,u) in winners)
            n+=abs(z)
            f+=z
            l+=z if b[u]<b[v] else -z
        rows.append([n,f,l])
    return len(winners),rows

def check(x,fixed,train=TRAIN):
    # Compare projections of ordered lists of novel names with duplicate votes removed.
    orders=[]
    lasts=[]
    repeats=[]
    for w,m in zip(x,fixed):
        banned={w[j] for j in m}
        free=[v for v in w if v not in banned]
        orders.append(list(dict.fromkeys(free)))
        lasts.append(list(dict.fromkeys(reversed(free))))
        repeats.append({v for v,c in Counter(free).items() if c>1})
    panelsets=[set(s) for s in orders]
    pairs=set()
    for i in train:
        for j in train:
            if j<i: pairs.update(combinations(sorted(panelsets[i]&panelsets[j]),2))
    votes={}
    for u,v in pairs:
        val=sum(1 if orders[i].index(u)<orders[i].index(v) else -1 for i in train if u in panelsets[i] and v in panelsets[i])
        if val: votes[u,v]=1 if val>0 else -1
    rows=[]
    for i in TEST:
        hits=[(u,v,z) for (u,v),z in votes.items() if u in panelsets[i] and v in panelsets[i]
              and (u in repeats[i] or v in repeats[i])]
        f=sum(z if orders[i].index(u)<orders[i].index(v) else -z for u,v,z in hits)
        l=sum(z if lasts[i].index(u)>lasts[i].index(v) else -z for u,v,z in hits)
        rows.append([len(hits),f,l])
    return len(votes),rows

def rename(x,sets,g):
    y=[]
    for w,s in zip(x,sets):
        names=sorted(s)
        mapping=dict(zip(names,g.sample(names,len(names))))
        y.append([mapping.get(v,v) for v in w])
    return y

def adjusted(p):
    a,b=sorted(p)
    return [min(1,max(4*a,3*v)) for v in p]

def run():
    t=time.monotonic()
    x,fixed=load()
    sets=list(map(set,eligible(x,fixed)))
    def trial(w,key,m):
        plan=setup(w,fixed)
        observed=predictions(timings(w,sets))
        assert check(w,fixed)==observed
        n,f,d=totals(observed)
        results={}
        for law in ('N','label'):
            hits=[0,0]
            sizes=Counter()
            for j in range(m):
                g=rng(f'single-{key}-{law}',j)
                y=draw(plan,g) if law=='N' else rename(w,sets,g)
                calc=predictions(timings(y,sets))
                assert check(y,fixed)==calc
                z,a,b=totals(calc)
                sizes[z]+=1
                hits[0]+=not z or a*n>=f*z
                hits[1]+=not z or b*n>=d*z
            results[law]=dict(hits=hits,sizes=sizes)
        p=[(max(r['hits'][i] for r in results.values())+1)/(m+1) for i in range(2)]
        adj=adjusted(p)
        return dict(actual=observed,totals=[n,f,d],laws=results,holm=adj,call=n>0 and f>0 and d>0 and max(adj)<=.05)
    drops=[]
    for i in TRAIN:
        train=tuple(j for j in TRAIN if j!=i)
        a=predictions(timings(x,sets),train)
        assert a==check(x,fixed,train)
        drops.append(a)
    out=dict(eye=trial(x,'eye',999),drops=drops,sizes=list(map(len,sets)))
    print(out,flush=True)
    for arm in ['common','independent']:
        cases=[]
        for i in range(24):
            y=plant(setup(x,fixed),sets,rng('single-'+arm,i),arm=='common')
            cases.append(trial(y,f'{arm}-{i}',199))
        out[arm]=cases
        print(arm,sum(c['call'] for c in cases),flush=True)
    out['seconds']=time.monotonic()-t
    (OUT/'single.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'])

if __name__=='__main__': run()
