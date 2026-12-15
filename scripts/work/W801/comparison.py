"""Resolve a single ambiguous comparison, with transient private schedules."""
from complete import *
from phase import schedule

def runone():
    start = time.monotonic()
    name,cell,B,msgs,rows = next(u for u in cases() if u[0]=='L4' and u[1]==(1,1,'U0',0))
    spec = '0 2048 1 10\n82 0 0 0 82 9 '+c.pack(rows)+'\n'
    response = subprocess.run([str(GEN/'comparison')],input=spec,text=True,stdout=subprocess.PIPE,check=True)
    choices = {}
    detail = {}
    for line in response.stdout.splitlines():
        tag,*v = line.split()
        if tag=='R':
            _,trials,edges,tri,op,perm,fours,na,ns,*groups = map(int,v)
            rec = dict(trials=trials,edges=edges,triangles=tri,optional=op,permanent=perm,fours=fours)
            ref = json.loads((OUT/'private.json').read_text())['data']['L4/82-c1-U0']
            assert rec==ref['totals'] and not fours
        if tag=='W':
            delay,gap,d,*g = map(int,v)
            choices[tuple(g)] = delay,gap,d
    pairs = {g for g in choices if len(g)==2}
    triples = [mask(g) for g in choices if len(g)==3]
    assert len(triples)==na==108
    budget = Budget()
    sol,stats = exact(82,37,pairs,triples,budget)
    detail.update(pairs=len(pairs),triples=len(triples),decision=sol is not None,stats=stats)
    assert sol is not None, "A new negative would require the alternate search."
    if sol is not None:
        assert len(sol)==37
        owner = {x:g for g in sol for x in members(g)}
        assert set(owner)==set(range(n))
        orders = {}
        for g in sol:
            delay,gap,d = choices[tuple(members(g))]
            q = schedule(82,gap,delay,136)
            orders[g] = [invert(row) for row in q] if d else q
        for z,msg in zip(rows,msgs):
            last = {}
            predicted = []
            for t,y in enumerate(z):
                g = owner[y]
                p = [x for x in orders[g][t] if x in owner and owner[x]==g]
                x = p[0]
                if x!=y:
                    assert last.get(g)==x
                    x=p[1]
                predicted.append(x)
                last[g]=x
            assert predicted==z and physical(B,1,'U0',z,msg[:1])==msg==encode(B,1,'U0',z,msg[:1])
        detail['replayed']=sum(map(len,rows))
    info = dict(info=detail,wall=time.monotonic()-start,cpu=time.process_time(),
                child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime)
    print(info)
    save('comparison',info)
if __name__=='__main__':runone()
