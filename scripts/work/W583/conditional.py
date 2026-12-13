from paths import *

def pattern(x):
    first={}
    return [first.setdefault(y,i) for i,y in enumerate(x)]

def permute(p,r):
    q=[]
    for v,ix in zip(p,free):
        raw=[v[i] for i in ix]
        h=Counter(raw)
        groups=[sorted(k for k in h if h[k]==n) for n in sorted(set(h.values()))]
        w=v.copy()
        for _ in range(100000):
            m={}
            for g in groups:
                s=g.copy()
                r.shuffle(s)
                m.update(zip(g,s))
            for i in ix:w[i]=m[v[i]]
            if clean(w):break
        else:raise RuntimeError('name cap')
        assert pattern(raw)==pattern([w[i] for i in ix])
        q.append(w)
    verify(p,q)
    return q

def evaluate(p,arm,n):
    obs=trial(p)+(diag(p),)
    null=Counter()
    for i in range(n):
        q=permute(p,rng(arm,i))
        cells,s=details(q)
        assert s[0]==diag(q)
        null[trial(q)+(s[0],)]+=1
    tails=[1+sum(y for x,y in null.items() if x[k]>=v) for k,v in enumerate(obs)]
    return dict(observed=obs,tails=tails,adjusted=holm(tails,n),den=n+1,
                counts=sorted(null.items()) if n>199 else None)

if __name__=='__main__':
    t=perf_counter()
    p=load()
    result={}
    for arm in ['neg','pos']:
        rows=[]
        for i in range(24):
            r=rng('path'+arm,i)
            q=inject(p,r)[0] if arm=='pos' else shuffle(p,r)
            rows.append(evaluate(q,f'names{arm}-{i}',199))
        result[arm]=rows
        print(arm,[sum(x['adjusted'][j]<=10 for x in rows) for j in range(3)],perf_counter()-t,flush=True)
    result['eye']=evaluate(p,'names',9999)
    result['seconds']=perf_counter()-t
    print({k:v for k,v in result['eye'].items() if k!='counts'},result['seconds'])
    (out/'conditional.json').write_text(json.dumps(result)+'\n')
