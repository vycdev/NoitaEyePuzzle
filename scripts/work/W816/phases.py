"""Allow two postreset biases chosen by panel. No common-history shortcut."""
from itertools import product
from pairs import *
from scan import submit,catalogue
from compact import physical

def assignment(i,m,n):
    if i==0:return [0]*n
    a,b=divmod(i-1,(1<<(n-1))-1)
    assert a+1<m
    return [0]+[(a+1)*((b+1>>j)&1) for j in range(n-1)]

def controls(proc,cat):
    sizes={}
    for m in (3,4,6):
        for n in range(2,6):
            expected={tuple((x-p[0])%m for x in p) for p in product(range(m),repeat=n) if len(set(p))<=2}
            menu=[tuple(assignment(i,m,n)) for i in range(1+((1<<(n-1))-1)*(m-1))]
            assert set(menu)==expected and len(menu)==len(expected)
            sizes[str((m,n))]=len(menu)
    stats=[]
    for cid in range(48):
        c=L.Cell(cid)
        m=c.A
        r=rng('bias',cid)
        choice=r.randrange(1,1+255*(m-1))
        offsets=assignment(choice,m,9)
        U,V=[[r.randrange(m) for _ in range(83)] for j in range(2)]
        first=r.randrange(m+1)
        wires=[]
        for p,n in enumerate(lengths):
            w=[B.C0[p],66,5][:c.frame]
            g=c.first_prev()
            h=None
            for t in range(n+1-c.frame):
                row=first if t==0 else (U[g]-V[h]+c.tape[t]+offsets[p])%m
                j=r.randrange(m)
                deck=list(c.B)
                deck.remove(g)
                h,g=g,deck[c.Q[row][c.C[j]]]
                w.append(g)
            wires.append(w)
        z=submit(proc,c,wires,7,cat[m].index(c.C),1,1,choice)
        assert z['yes']==1
        stats.append([cid,choice,z['nodes']])
    return dict(sizes=sizes,plants=stats)

def run(proc,cat,samples,budget):
    start=process_time()
    a=b=0.
    results={}
    for i,(name,wires,decks) in enumerate(samples):
        rows=results[name]=[]
        material=list(V.material())
        for cid in range(48):
            c=L.Cell(cid,decks)
            deck,Q,C,tape,f=physical(cid,None if name=='eyes' else decks,material)
            assert tuple(deck)==c.B and tuple(map(tuple,Q))==c.Q
            assert list(C)==c.C and tape==c.tape and f==c.frame
            cap=max(0,(budget-5-(process_time()-start)-max(a,b))/((len(samples)-i)*48-cid))
            limit=.8 if name=='eyes' else .025
            z=submit(proc,c,wires,6,cat[c.A].index(c.C),cap,limit)
            a+=z['cpu']-z['b'];b+=z['cpu']-z['a']
            rows.append(z)
        print(name,{k:sum(z[k] for z in rows) for k in ('count','proof','unknown','yes')},
              process_time()-start,a,b,flush=True)
    return dict(cpu=[process_time()-start,a,b],packets=results)

if __name__=='__main__':
    I.prepare()
    with process('phases') as proc:
        cat,_=catalogue(proc)
        report=dict(controls=controls(proc,cat))
        w,_=public()
        samples=list(packets(w))
        for label,group,budget in (('null',samples[:-1],110),('eyes',samples[-1:],280)):
            report[label]=run(proc,cat,group,budget)
            save('phases',report)
