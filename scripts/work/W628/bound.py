from price import *
from functools import lru_cache

def schedules(g):
    def extend(c,m):
        yield c
        while m:
            u=m&-m
            m-=u
            yield from extend(c|u,m&~g[u.bit_length()-1])
    return extend(0,sum(1<<v for v in g))

def exact_bound(x,d,returns=False):
    g,p=events(x)
    k=max(p)[0]+d.get('extra',0)
    scale=d['scale']
    weights=[{int(v):w for v,w in row.items()} for row in d['weights']]
    bonus=d['bonus']
    penalty=d['penalty']
    assert len(bonus)==len(penalty)==83 and len(weights)==len(x)
    assert all(isinstance(z,int) and z>=0 for z in bonus+penalty+[w for row in weights for w in row.values()])
    assert scale>0
    values=[bonus[v]*scale-penalty[v] for v in range(83)]
    plans=[]
    def plan(h,w):
        @lru_cache(None)
        def mw(m):
            if not m:return 0
            u=m&-m
            v=u.bit_length()-1
            return max(mw(m^u),w[v]+mw(m&~(h[v]|u)))
        allv=sum(1<<v for v in w)
        def extra(c):
            m=allv
            for v in bits(c):
                m&=~(h.get(v,0)|(1<<v))
            return mw(m)
        return extra
    for s,w in zip(x,weights):
        h,_=events([s])
        assert w.keys()<=h.keys()
        for v,z in w.items():values[v]+=z
        plans.append(plan(h,w))
    qs=d.get('cliques',[])
    for q in qs:
        assert len(q)==k+18 and all(g[v]>>u&1 for v,u in itertools.combinations(q,2))
    if qs:
        assert all(z==1 or any(v not in q for q in qs) for v,z in enumerate(bonus))
    else:assert set(bonus)=={1}
    masks=[sum(1<<v for v in q) for q in qs]
    gains={c:sum(values[v] for v in bits(c))+sum(f(c) for f in plans)
           for c in schedules(g) if all(c&q for q in masks)}
    best=max(gains.values())
    if returns:return sum(values),best,gains
    numerator=sum(values)-k*best
    return numerator,scale,best

def save(frame,x,arm):
    rows,_=problem(x,'strong' if arm.startswith('plus') else arm)
    vals=list(map(float,(TMP/(frame+'_'+arm+'.txt')).read_text().splitlines()[-1].split()[1:]))
    qs,core,_=eligible(events(x)[0])
    score=-1000
    for scale in ([11,1000,1000000] if arm=='strong' else [1000000,100000000]):
        w=[round(z*scale) for z in vals]
        d=dict(scale=scale,bonus=[1 if arm!='equal' or core>>v&1 else 2 for v in range(83)],penalty=w[-83:],weights=[])
        if arm.startswith('plus'):d['extra']=int(arm[4:])
        if arm=='equal':d['cliques']=[list(bits(q)) for q in qs]
        for row in rows:
            d['weights'].append({v:z for v,z in zip(row,w) if z})
            w=w[len(row):]
        assert len(w)==83
        a,b,c=exact_bound(x,d)
        if a/b>score:
            score=a/b
            best=d
            print(frame,arm,a,b,c,score,flush=True)
    (OUT/f'{frame}_{arm}.json').write_text(json.dumps(best)+'\n')

    return exact_bound(x,best)

if __name__=='__main__':
    for frame,t in [('body',0),('payload',1)]:save(frame,[s[t:] for s in inputs()],sys.argv[1])
