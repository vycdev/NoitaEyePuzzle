"""Possible terminal outputs on synthetic packets. Never loads the Eye messages."""
import json
from time import process_time,monotonic
from itertools import product
from collections import Counter
import model as M
import practice
from decision import decide,process
from model import D,rng


def envelope(proc,m,e,base,rev,choices,rows,initial,physical,limits,end):
    checked=set()
    a=b=0
    solves=[]
    for r,witness in initial:
        physical(r,witness)
        checked.update(rows[r])
    local=set().union(*(rows[r] for r in choices))
    while checked!=local:
        allowed={j for j in choices if rows[j]-checked}
        left=tuple(min(end-monotonic(),v-w) for v,w in zip(limits,(a,b)))
        if min(left)<=0:
            return checked,False,solves
        info,sol=decide(proc,m,base|{e:D.bits(allowed)},rev|{e:allowed},left)
        a+=info['a']
        b+=info['b']
        solves.append(info)
        if info['F']=='UNKNOWN':
            return checked,False,solves
        if sol is None:
            return checked,True,solves
        r=(sol[e[0]]-sol[e[1]])%m
        assert r in allowed
        physical(r,sol)
        checked.update(rows[r])
    return checked,True,solves


def tiny(proc):
    r=rng('terminal_toy')
    counts=Counter()
    for i in range(300):
        m=2+i%3
        e=(0,2)
        edges={(u,v):r.randrange(1,1<<m) for u in (0,1) for v in (2,3)}
        rev={key:set(D.members(bits)) for key,bits in edges.items()}
        rows=[set(r.sample(range(7),m)) for _ in range(m)]
        expected=set()
        for sol in product(range(m),repeat=4):
            if all((sol[x]-sol[y])%m in allowed for (x,y),allowed in rev.items()):
                expected.update(rows[(sol[0]-sol[2])%m])
        got,complete,calls=envelope(proc,m,e,edges,rev,rev[e],rows,[],lambda x,s:None,
                                    (1,1),monotonic()+2)
        assert complete and got==expected
        counts[len(got)]+=1
    return counts


def holdout(proc,c,w,reset,H,k,p,end,project=None):
    t=len(w[p])-1-c.frame
    g=w[p][-2]
    e=(g,83+t)
    deck=list(c.B)
    deck.remove(g)
    rows=[{deck[c.Q[r][col]] for col in c.C} for r in range(30)]
    assert len(set(map(frozenset,rows)))==30
    shortened=[msg[:-1] if i==p else msg for i,msg in enumerate(w)]
    ys=[M.L.trace(c,v) for v in shortened]
    R,base,events=M.groups(c,shortened,ys)
    f,rev=M.forward(c,shortened)
    assert reset in R and R==f and base=={k:D.bits(x) for k,x in rev.items()}
    choices=rev.get(e,set(range(30)))
    local=set().union(*(rows[r] for r in choices))
    true=(H[g]+k[t])%30
    assert true in choices
    truth=dict(enumerate(H))
    truth.update({83+i:-a%30 for i,a in enumerate(k)})

    def verify(row,sol):
        assert (sol[g]-sol[e[1]])%30==row and row in choices
        hs=[sol.get(x,0) for x in range(83)]
        ks=[-sol.get(83+i,0)%30 for i in range(len(k))]
        # The nine physical prefixes are identical for all 30 extensions.
        M.replay(c,shortened,ys,reset,hs,ks)
        emitted=set()
        for j in range(30):
            # The terminal event uses no hidden state except the
            # predecessor and the fixed clock.
            pos=c.Q[(hs[g]+ks[t])%30][c.C[j]]
            wire=shortened[p]+[[x for x in c.B if x!=g][pos]]
            assert wire[:-1]==w[p][:-1] and c.D[row][deck.index(wire[-1])]==j
            emitted.add(wire[-1])
        assert emitted==rows[row]

    if project is not None:
        return project(e,base,rev,choices,rows,truth,verify)

    # Supplied k allows independent H domains. Only one H is
    # involved in this last event.
    _,_,fixed=M.fixed(30,base,rev,c.tape)
    permitted=set()
    if fixed is not None:
        for h in range(30):
            if all((h+c.tape[z-83])%30 in ok for (x,z),ok in rev.items() if x==g):
                supplied=dict(enumerate(fixed))
                supplied[g]=h
                supplied.update({i+83:-v%30 for i,v in enumerate(c.tape)})
                r=(h+c.tape[t])%30
                verify(r,supplied)
                permitted.update(rows[r])
    if p==4:
        assert all(t>=len(y) for y in ys) and len(choices)==30
        for r in choices:
            sol=truth|{e[1]:(H[g]-r)%30}
            verify(r,sol)
        return dict(local=len(local),size=len(local),complete=True,S=len(permitted))
    got,complete,calls=envelope(proc,30,e,base,rev,choices,rows,[(true,truth)],verify,
                                (30,30),end)
    assert rows[true]<=got<=local and (not complete or permitted<=got)
    return dict(local=len(local),size=len(got),complete=complete,S=len(permitted),calls=calls)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    report={'cases':[],'retry':[]}
    with process('anchor') as proc:
        report['tiny']=tiny(proc)
        earlier=json.loads((M.OUT/'finish.json').read_text())['controls']['verse']
        for info in earlier:
            if info['F']!='UNKNOWN':
                continue
            c,wires,js,r,H,k=practice.plant(info['cid'],info['mode'],'anchor')
            ys=[M.L.trace(c,v) for v in wires]
            stats,R,edges,rev=M.check(c,wires,ys)
            status,sol=decide(proc,30,edges,rev,(60,60))
            if sol is not None:
                M.replay_free(c,wires,ys,min(R),sol)
            assert status['F'] in ('yes','UNKNOWN')
            report['retry'].append(dict(cid=c.cid,mode=info['mode'],**status))
            print('retry',report['retry'][-1],flush=True)
        for info in earlier:
            if monotonic()-w>=1490:
                break
            c,wires,js,r,H,k=practice.plant(info['cid'],info['mode'],'anchor')
            x=holdout(proc,c,wires,r,H,k,0,w+1490)
            y=holdout(proc,c,wires,r,H,k,4,w+1490)
            report['cases'].append(dict(cid=c.cid,mode=info['mode'],E1=x,E3=y))
            report.update(wall=monotonic()-w,python=process_time()-t)
            M.save('terminal',report)
            print(c.cid,info['mode'],x['size'],x['complete'],y['size'],x['S'],flush=True)
