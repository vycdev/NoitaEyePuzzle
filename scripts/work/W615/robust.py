"""Minimum number of wildcard cells under equality constraints only."""
import itertools as it,json,time
from collections import Counter
import crib as c


def ignore(t,y):
    # Minimum vertex cover. Split independent components, include neighbor
    # of a leaf, otherwise branch on a maximum-degree vertex or all neighbors.
    adj=[set() for _ in t]
    for j in range(len(t)):
        for i in range(j):
            if (t[j]==t[i])!=(y[j]==y[i]):
                adj[i].add(j)
                adj[j].add(i)
    def cost(s):
        if not s: return 0
        deg={i:s&adj[i] for i in s}
        v=min(s,key=lambda i:len(deg[i]))
        if not deg[v]: return cost(s-{v})
        if len(deg[v])==1: return 1+cost(s-deg[v]-{v})
        comp={v}
        q=[v]
        while q:
            more=deg[q.pop()]-comp
            q.extend(more)
            comp.update(more)
        if comp!=s: return cost(comp)+cost(s-comp)
        v=max(s,key=lambda i:len(deg[i]))
        return min(1+cost(s-{v}),len(deg[v])+cost(s-deg[v]-{v}))
    return cost(set(range(len(t))))


def alternate(t,y):
    # Maximum retained weight. Only rank classes shared by several
    # text classes require capacity bits. No assignment is returned.
    groups={}
    owners={}
    for v,z in zip(t,y):
        groups.setdefault(v,Counter())[z]+=1
        owners.setdefault(z,set()).add(v)
    bits={z:1<<i for i,z in enumerate(z for z,g in owners.items() if len(g)>1)}
    state={0:0}
    for group in groups.values():
        opts=[(bits.get(z,0),n) for z,n in group.items()]
        new=state.copy()
        for mask,n in state.items():
            for bit,w in opts:
                if not mask&bit:
                    new[mask|bit]=max(new.get(mask|bit,0),n+w)
        state=new
    return len(y)-max(state.values())


def checked(t,y):
    a=ignore(t,y)
    assert a==alternate(t,y)
    return a


def tests():
    for i in range(500):
        r=c.rng('graph',i+1)
        n=r.randrange(1,11)
        t=r.choices('ABCD',k=n)
        y=r.choices(range(5),k=n)
        expected=next(k for k in range(n+1) if any(
            c.code([t[j] for j in sub])==c.code([y[j] for j in sub])
            for sub in it.combinations(range(n),n-k)))
        assert checked(t,y)==expected
    a,bs=c.texts()
    for b in bs:
        t=a+b
        y=c.code(t)
        assert checked(t,y)==0
        for j in range(len(t)):
            if t.count(t[j])>=2:
                z=y[:]
                z[j]=-1
                assert checked(t,z)==1


def observe(stats,group,n,coords):
    d=stats.setdefault(group,dict(freq=Counter(),minimum=100,ties=[]))
    d['freq'][n]+=1
    if n<d['minimum']:
        d.update(minimum=n,ties=[])
    if n==d['minimum']: d['ties'].append(coords)


if __name__=='__main__':
    start=time.monotonic()
    tests()
    packet=c.eyes()
    a,bs=c.texts()
    stats={}
    for m,b in zip(c.MODES,bs):
        for kind,u,i,v,j,y in c.windows(packet,11,32):
            observe(stats,m+'_'+kind,checked(a+b,y),[u,i,v,j])
        for k,x in zip(c.NAMES,packet):
            for j in range(len(x)-31):
                observe(stats,m+'_B',checked(b,x[j:j+32]),[k,j])
        print(m,{k:d['minimum'] for k,d in stats.items()},flush=True)
    stats['seconds']=time.monotonic()-start
    (c.OUT/'robust.json').write_text(json.dumps(stats,indent=1)+'\n')
