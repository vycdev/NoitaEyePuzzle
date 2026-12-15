"""More restrictive label nulls for the local three-window rejection."""
from nulls831 import *

def run():
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    head={r[0] for r in rows}|{66,5}
    opening=head|{x for p,q,n in w.TIES['opening_pairs'] for x in rows[p][1:n+1]}
    freq=Counter(x for row in rows for x in row[1:])
    plans=[]
    selected=[(p,a+1,q,b+1,n) for i,(p,a,q,b,n) in enumerate(w.TIES['trim_windows']) if SELECTED>>i&1]
    cols=[rows[p][i] for p,a,q,b,n in selected for p,s in [(p,a),(q,b)] for i in range(s,s+n)]
    assert len(cols)==120
    for arm,fixed in enumerate([head,opening,head]):
        names=sorted(set(range(83))-fixed)
        groups=[names] if arm<2 else [[i for i in names if freq[i]==n] for n in sorted(set(freq.values()))]
        moving={i for g in groups if len(g)>1 for i in g}
        plans.append(dict(arm=arm,groups=groups,movable=len(moving),positions=sum(x in moving for x in cols),
                          failures=[],changed=[]))
    for i in range(255):
        for plan in plans:
            r=rng('conditional',plan['arm'],i)
            f=list(range(83))
            for g in plan['groups']:
                for u,v in zip(g,r.sample(g,len(g))):f[u]=v
            wire=[[row[0]]+[f[x] for x in row[1:]] for row in rows]
            assert all(f[x]==x for x in head)
            assert plan['arm']!=1 or all(f[x]==x for x in opening)
            if plan['arm']==2:assert Counter(x for g in wire for x in g[1:])==freq
            assert sorted(f)==list(range(83))
            plan['changed'].append(sum(x!=f[x] for x in cols))
            fail=next((m for m,k in family() if not decision(wire,m,1)),0)
            if fail:assert not decision(wire,fail,0)
            plan['failures'].append(fail)
        if (i+1)%32==0:print(i+1,round(time.process_time()-t,2),flush=True)
        if time.process_time()-t>90:break
    for p in plans:print(p['arm'],p['movable'],p['positions'],Counter(p['failures']))
    save('conditional',dict(plans=plans,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run()
