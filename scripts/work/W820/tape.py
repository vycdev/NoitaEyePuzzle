from decision import *
from collections import Counter


def groups(spec):
    rows=sorted(table(*spec))
    return [next(i for i,row in enumerate(rows) if y in row) for y in range(N)]


def solve_tape(cases,cap):
    data=''
    for T,q,mode,book,ev in cases:
        fields=[cap,T,q,mode,len(book),len(ev),*book]
        data+=' '.join(map(str,it.chain(fields,it.chain.from_iterable(ev))))+'\n'
    run=subprocess.run([str(GEN/'tape')],input=data,text=True,stdout=subprocess.PIPE,check=True)
    lines=run.stdout.splitlines()
    assert len(lines)==len(cases)
    out=[]
    for case,line in zip(cases,lines):
        T,q,mode,book,ev=case
        free,a1,a2,x,y,z,D,*draws=map(int,line.split())
        witness=None
        if a1==1:
            assert len(draws)==T and all(0<=v<D for v in draws)
            masks=[sum(1<<y for y,j in enumerate(book) if j==i) for i in range(max(book)+1)]
            test=[(r,h,draws[t]) for r,h,t in ev]
            witness=verify((len(book),D,mode,q,len(book),test),masks)
        else:assert not draws
        assert not (free==0 and a1==1)
        out.append(([free,a1,a2,x,y,z],witness,draws,D))
    return out


def replay(B,rule,msgs,tr,case,solution):
    T,q,mode,book,ev=case
    result,tab,draws,D=solution
    if not tab:return
    orders,where=tab
    st=w.start_of(*rule)
    for msg,row in zip(msgs,tr):
        ranks=[]
        for t,(r,x) in enumerate(row):
            cur=orders[x%q][where[r]]
            ranks.append(cur[c.ordinal(draws[t],len(cur),mode,D)])
        if rule[0]=='SD':
            out=w.enc_sd(B,ranks,st,msg[:st])
        else:
            out=w.enc_machine(B,ranks,rule[1],msg[:st])
        assert out==msg


def cases_for(tr,spec,q,mode):
    ev=sorted({(y,x,t) for row in tr for t,(y,x) in enumerate(row)})
    return max(map(len,tr)),q,mode,groups(spec),ev


def controls():
    start=cpu()
    g=rng('tape')
    stats=Counter()
    tiny=[]
    for i in range(600):
        n=5
        book=g.choice([[0,0,1,1,1],[0,1,1,1,1],[0,0,0,1,2]])
        ev=[(g.randrange(n),g.randrange(3),g.randrange(3)) for _ in range(i%14)]
        tiny.append((3,1+i%3,(i//3)%2,book,ev))
    for (T,q,mode,book,ev),(res,tab,draws,D) in zip(tiny,solve_tape(tiny,5000)):
        constraints=[]
        for (r,x,t),(s,y,u) in it.combinations(ev,2):
            if x%q==y%q and book[r]==book[s]:
                constraints.append((book.count(book[r]),t,u,r==s))
        def valid(d):
            return all((d[t][m-1]==d[u][m-1])==same for m,t,u,same in constraints)
        atoms={tuple(c.ordinal(z,m,mode,24) for m in range(1,5)) for z in range(24)}
        ok=any(valid(d) for d in it.product(atoms,repeat=T))
        free=all(any(all((d[t]==d[u])==same for k,t,u,same in constraints if k==m)
                     for d in it.product(range(m),repeat=T)) for m in range(1,5))
        assert res[:3]==[int(free),int(ok),int(ok)]
        stats['tiny']+=1
        stats['positive']+=ok
        stats['independent']+=free
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for mode in range(2):
                q=g.choice([16,83])
                B,st=d[base],w.start_of(*rule)
                spec=(lang,g.choice(b.CHARTS),'')
                raw=table(*spec)
                orders=[[g.sample(row,len(row)) for row in raw] for x in range(q)]
                # Include exact breakpoints using a common even denominator.
                draw=[g.randrange(5040) for _ in range(max(c.LENS))]
                draw[0:4]=[0,2520,504,5039]
                msgs=[]
                for j,L in enumerate(c.LENS):
                    off=g.randrange(len(text)-L-1)
                    head=[B[74+j],66,5][:st]
                    deck=B[:]
                    if st==3:
                        k=deck.index(5)
                        deck[k],deck[0]=deck[0],5
                    for t,z in enumerate(text[off:off+L+1-st]):
                        prev=deck[0]
                        group=orders[B.index(prev)%q][alpha.index(z)]
                        y=group[c.ordinal(draw[t],len(group),mode,5040)]
                        if rule[0]=='SD':
                            deck[0]=[x for x in B if x!=prev][y]
                        else:
                            deck[0],deck[y+1]=deck[y+1],deck[0]
                            if rule[1].endswith('U1'):deck=[deck[0]]+deck[y+2:]+deck[1:y+2]
                        head.append(deck[0])
                    msgs.append(head)
                tr=trace(B,rule,msgs)
                case=cases_for(tr,spec,q,mode)
                solution=solve_tape([case],3000)[0]
                assert 0 not in solution[0][:3]
                replay(B,rule,msgs,tr,case,solution)
                stats['supplied']+=1
                stats['constructed']+=solution[0][1]==1
                stats['second']+=solution[0][2]==1
    stats['cpu']=cpu()-start
    print(stats,flush=True)
    save('tape_controls',stats)


def run():
    output={}
    specs=[(l,chart,'') for l in (0,1) for chart in b.CHARTS]
    null_start=None
    for pid,d,msgs in packets():
        start=cpu()
        results={}
        if pid!='eyes' and null_start is None:null_start=start
        for base,rule in c.RULES:
            if null_start is not None and cpu()-null_start>34:break
            key=c.name(base,rule)
            B=d[base]
            tr=trace(B,rule,msgs)
            if tr is None:continue
            cases=[cases_for(tr,spec,q,mode) for q in (16,83) for spec in specs for mode in (0,1)]
            values=solve_tape(cases,3000 if pid=='eyes' else 150)
            for case,solution in zip(cases,values):replay(B,rule,msgs,tr,case,solution)
            results[key]=[v[0] for v in values]
        output[pid]=dict(cpu=cpu()-start,results=results)
        print(pid,output[pid]['cpu'],Counter(tuple(z[:3]) for row in results.values() for z in row),flush=True)
        save('tape',dict(q=[16,83],specs=specs,samplers=['F','R'],fields=['free','direct','components','steps_a','steps_free','steps_b'],packets=output))
        if null_start is not None and cpu()-null_start>34:break


if __name__=='__main__':
    controls()
    run()
