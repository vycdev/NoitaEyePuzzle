"""Small certificates of tape impossibility. No names or assigned digits saved."""
from tape import *
from collections import defaultdict,deque


def path(adj,source,dest):
    queue=deque([(source,[])])
    seen={source}
    while queue:
        v,edges=queue.popleft()
        if v==dest:return edges
        for u,w in adj.get(v,[]):
            if u not in seen:
                queue.append((u,edges+[w]))
                seen.add(u)


def inspect(book,events,bygroup):
    # A clock must choose one digit per scope. The previous card selects
    # a permutation. A repeated rank at that card thus equates two clocks.
    rows=defaultdict(list)
    for r,x,t in events:rows[book[r],x].append((t,r))
    paths=defaultdict(lambda:defaultdict(list))
    forbidden=[]
    for (j,x),row in rows.items():
        m=book.count(j)
        if m==1:continue
        scope=j if bygroup else m
        for (t,r),(u,s) in it.combinations(row,2):
            edge=[t,r,x,u,s]
            if r==s:
                paths[scope][t].append((u,edge))
                paths[scope][u].append((t,edge))
            else:forbidden.append((scope,t,u,edge))
    out={}
    for k,t,u,edge in forbidden:
        eq=path(paths[k],t,u)
        if eq is not None:
            m=book.count(k) if bygroup else k
            if m not in out or len(out[m])>len(eq)+1:out[m]=[edge]+eq
    for m,cert in out.items():
        component={cert[0][0]}
        for i,(t,r,x,u,s) in enumerate(cert):
            assert (r,x,t) in events and (s,x,u) in events
            assert book[r]==book[s] and book.count(book[r])==m
            if bygroup:assert book[r]==book[cert[0][1]]
            if i:
                assert r==s and (t in component or u in component)
                component.update((t,u))
            else:assert r!=s
        assert cert[0][3] in component
    return out


def checks():
    start=cpu()
    g=rng('short')
    stats=Counter()
    for _ in range(500):
        book=[0,0,1,1]
        ev=[(g.randrange(4),g.randrange(4),g.randrange(4)) for i in range(g.randrange(15))]
        for separate in (True,False):
            scopes=2 if separate else 1
            def fits(choices):
                claims={}
                for y,x,t in ev:
                    j=book[y]
                    value=choices[t+4*(j if separate else 0)]^(y%2)
                    if claims.setdefault((j,x),value)!=value:return False
                return True
            truth=any(map(fits,it.product(range(2),repeat=4*scopes)))
            reject=bool(inspect(book,ev,separate))
            assert not (reject and truth)
            stats['tiny']+=1
            stats['true']+=truth
            stats['rejected']+=reject
    for n in range(48):
        layout=groups((n%2,b.CHARTS[n%3],''))
        orders={}
        digits={}
        ev=[]
        for _ in range(1000):
            j=g.randrange(max(layout)+1)
            t,x=g.randrange(136),g.randrange(83)
            if (j,x) not in orders:
                row=[r for r,z in enumerate(layout) if j==z]
                g.shuffle(row)
                orders[j,x]=row
            m=len(orders[j,x])
            digit=digits.setdefault((m,t),g.randrange(m))
            ev.append((orders[j,x][digit],x,t))
        for mode in (True,False):assert not inspect(layout,ev,mode)
        stats['schedules']+=1
    stats['cpu']=cpu()-start
    return stats


def run():
    control=checks()
    output={}
    for pid,d,msgs in packets():
        start=cpu()
        results={}
        for base,rule in c.RULES:
            tr=trace(d[base],rule,msgs)
            if tr is None:continue
            for lang,chart in it.product([0,1],b.CHARTS):
                T,q,mode,book,ev=cases_for(tr,(lang,chart,''),83,0)
                shared=inspect(book,ev,False)
                independent=inspect(book,ev,True)
                key=c.name(base,rule)+'-'+b.LANGS[lang]+'-'+chart
                if pid=='eyes':assert shared
                results[key]=[shared,independent] if pid=='eyes' else [bool(shared),bool(independent)]
        count=Counter(tuple(map(bool,v)) for v in results.values())
        print(pid,round(cpu()-start,3),count,flush=True)
        output[pid]=dict(cpu=cpu()-start,results=results)
    save('short',dict(checks=control,packets=output))


if __name__=='__main__':run()
