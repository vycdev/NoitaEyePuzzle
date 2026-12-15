"""Complete the independent-clock-per-group relaxation."""
from conflicts import *
from color import color


def digit_assignment(ev,book):
    # Compute equality components by class membership, then color their
    # incompatibility graphs. A positive replay checks all original visits.
    by=defaultdict(list)
    for y,x,t in ev:by[book[y]].append((y,x,t))
    graph=[]
    tasks=[]
    for j,row in by.items():
        root={t:t for y,x,t in row}
        def find(t):
            while t!=root[t]:t=root[t]
            return t
        for (u,x,t),(v,y,s) in it.combinations(row,2):
            if (u,x)==(v,y):root[find(t)]=find(s)
        ids={t:find(t) for t in root}
        nodes=sorted(set(ids.values()))
        edges=[0]*len(nodes)
        for (u,x,t),(v,y,s) in it.combinations(row,2):
            if x==y and u!=v:
                a,b=nodes.index(ids[t]),nodes.index(ids[s])
                if a==b:return False
                edges[a]|=1<<b
                edges[b]|=1<<a
        if not any(edges):
            tasks.append((j,ids,nodes,None))
            continue
        assert len(edges)<=83
        tasks.append((j,ids,nodes,len(graph)))
        graph.append(edges)
    tables=color(graph,100000,1000)
    lookup={}
    for j,ids,nodes,k in tasks:
        if k is None:cols=[0]*len(nodes)
        else:
            (clique,lo,hi,_,_),cols=tables[k]
            if clique>book.count(j):return False
            if hi>book.count(j):return None
        for t in ids:lookup[j,t]=cols[nodes.index(ids[t])]
    return lookup


def spell(solution,book,ev):
    use={}
    for y,x,t in ev:
        j=book[y]
        digit=solution[j,t]
        a=use.setdefault((j,x),[None]*book.count(j))
        assert a[digit] in (None,y)
        a[digit]=y
    for (j,x),a in use.items():
        fill=iter(y for y,g in enumerate(book) if g==j and y not in a)
        a[:]=[next(fill) if y is None else y for y in a]
        assert len(set(a))==len(a)
    for y,x,t in ev:
        j=book[y]
        assert use[j,x][solution[j,t]]==y
    return use


def controls():
    g=rng('separate')
    for n in range(48):
        layout=groups((n%2,b.CHARTS[n%3],''))
        ev=[]
        digits={}
        orders={}
        for _ in range(500):
            j=g.randrange(max(layout)+1)
            t,x=g.randrange(136),g.randrange(83)
            if (j,x) not in orders:
                row=[r for r,z in enumerate(layout) if j==z]
                g.shuffle(row)
                orders[j,x]=row
            digit=digits.setdefault((j,t),g.randrange(len(orders[j,x])))
            ev.append((orders[j,x][digit],x,t))
        solution=digit_assignment(ev,layout)
        assert solution
        spell(solution,layout,ev)


def main():
    start=cpu()
    controls()
    results={}
    short=json.load((OUT/'short.json').open())['packets']
    for pid,d,msgs in packets():
        selected={}
        for base,rule in c.RULES:
            B=d[base]
            tr=trace(B,rule,msgs)
            if tr is None:continue
            for lang,chart in it.product([0,1],b.CHARTS):
                key=c.name(base,rule)+'-'+b.LANGS[lang]+'-'+chart
                if short[pid]['results'][key][1]:continue
                T,q,mode,book,ev=cases_for(tr,(lang,chart,''),83,0)
                data=digit_assignment(ev,book)
                if data:
                    use=spell(data,book,ev)
                    st=w.start_of(*rule)
                    for msg,row in zip(msgs,tr):
                        ranks=[use[book[r],x][data[book[r],t]] for t,(r,x) in enumerate(row)]
                        if rule[0]=='SD':out=w.enc_sd(B,ranks,st,msg[:st])
                        else:out=w.enc_machine(B,ranks,rule[1],msg[:st])
                        assert out==msg
                selected[key]=1 if data else (0 if data is False else -1)
        results[pid]=selected
    print(results['eyes'],Counter(v for k,r in results.items() if k!='eyes' for v in r.values()))
    save('pergroup',dict(cpu=cpu()-start,practices=48,packets=results))


if __name__=='__main__':main()
