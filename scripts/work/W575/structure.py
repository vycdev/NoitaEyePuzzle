"""Source-independent impossibility only. Never request a model from either solver."""
from itertools import combinations
from time import monotonic
import signal
import z3
from pysat.solvers import Minisat22
from screen import OUT, eyes, code, tokens, json, MODES, books


def zero_set(t):
    return {t[0]} | {x for x in set(t) if len({a for a,b in zip(t,t[1:]) if b==x})>1}


def logic(t,kind,weak=False,source=None):
    n=len(t)
    sort=z3.DeclareSort('Endpoint')
    x=z3.Consts(' '.join('a%d'%i for i in range(n+1)),sort)
    solver=z3.SolverFor('QF_UF')
    solver.set(timeout=30000)
    if source is not None:
        letters={c:z3.Const('l%d'%i,sort) for i,c in enumerate(set(source))}
        solver.add(z3.Distinct(list(letters.values())))
        solver.add([a==letters[b] for a,b in zip(x,source)])

    def same(i,j):
        p=z3.And(x[i]==x[j],x[i+1]==x[j+1])
        if kind[0]=='U':
            return z3.Or(p,z3.And(x[i]==x[j+1],x[i+1]==x[j]))
        return p

    flags=[z3.BoolVal(False)]
    for i in range(1,n):
        flags.append(z3.And(same(i-1,i),z3.Not(flags[-1])) if kind[1]=='C' and not weak else flags[0])
    forced=zero_set(t) if weak else set(t)
    first={}
    for i,a in enumerate(t):
        if a in first:
            j=first[a]
            solver.add(same(i,j),flags[i]==flags[j])
        else:
            if a in forced:
                for b,j in first.items():
                    if b in forced:
                        solver.add(z3.Implies(same(i,j),flags[i]!=flags[j]))
            first[a]=i
    return str(solver.check())


def relation(t,kind,weak=False,source=None,budget=0):
    # e(i,j) is the proposition that the two letter sites coincide.
    # No symbolic letter or orientation variable is needed.
    n=len(t)
    with Minisat22() as sat:
        add=sat.add_clause
        top=0
        def var():
            nonlocal top
            top+=1
            return top
        truth=var()
        add([truth])
        e=[[truth]*(n+1) for _ in range(n+1)]
        for i,j in combinations(range(n+1),2):
            a=e[i][j]=e[j][i]=var()
            if source is not None:
                add([a if source[i]==source[j] else -a])
        if source is None:
            for i,j,k in combinations(range(n+1),3):
                a,b,c=e[i][j],e[j][k],e[i][k]
                add([-a,-b,c])
                add([-a,b,-c])
                add([a,-b,-c])
        def both(a,b):
            c=var()
            add([-c,a])
            add([-c,b])
            add([c,-a,-b])
            return c
        def pair(i,j):
            a=both(e[i][j],e[i+1][j+1])
            if kind[0]=='O':
                return a
            b=both(e[i][j+1],e[i+1][j])
            return -both(-a,-b)
        odd=[-truth]*n
        if kind[1]=='C' and not weak:
            for i in range(1,n):
                odd[i]=both(-odd[i-1],pair(i-1,i))
        flexible={b for a,b in zip(t,t[1:]) if b!=t[0] and
                  all(y!=b or x==a for x,y in zip(t,t[1:]))} if weak else set()
        if budget:
            from pysat.card import CardEnc
            errors=[var() for _ in t]
            sat.append_formula(CardEnc.atmost(errors,bound=budget,top_id=top))
            # Reserve all auxiliary indices before allocating pair variables.
            top=sat.nof_vars()
        for i,j in combinations(range(n),2):
            guard=[errors[i],errors[j]] if budget else []
            if t[i]==t[j]:
                add(guard+[pair(i,j)])
                add(guard+[-odd[i],odd[j]])
                add(guard+[odd[i],-odd[j]])
            elif t[i] not in flexible and t[j] not in flexible:
                p=pair(i,j)
                add(guard+[-p,odd[i],odd[j]])
                add(guard+[-p,-odd[i],-odd[j]])
        signal.signal(signal.SIGALRM,lambda *_:sat.interrupt())
        signal.alarm(30)
        try:
            return {True:'sat',False:'unsat',None:'unknown'}[sat.solve_limited(expect_interrupt=True)]
        finally:
            signal.alarm(0)


def partitions(n,prefix=()):
    if len(prefix)==n:
        yield prefix
    else:
        for i in range(max(prefix,default=-1)+2):
            yield from partitions(n,prefix+(i,))


def tiny():
    counts={}
    for kind in ('OP','UP','OC','UC'):
        total=legal=0
        for n in range(1,6):
            admitted={tuple(code(tokens(''.join(map(str,x)),'XXX'+kind))) for x in partitions(n+1)}
            for t in partitions(n):
                expected='sat' if t in admitted else 'unsat'
                assert logic(t,kind)==relation(t,kind)==expected
                if kind[1]=='C':
                    a=logic(t,kind,True)
                    assert a==relation(t,kind,True) and (a=='sat' or t not in admitted)
                total+=1
                legal+=t in admitted
        counts[kind]=[total,legal]
    return counts


def controls():
    data=json.loads((OUT/'screen.json').read_text())
    b=books()
    count=0
    for m in MODES:
        for r,k,n,*_ in data['controls'][m]:
            s=''.join(b[m[:2]][r-1])[::1 if m[2]=='F' else -1][k:k+n+1]
            t=code(tokens(s,m))
            assert relation(t,m[3:],source=s)=='sat'
            count+=1
    return count


if __name__=='__main__':
    start=monotonic()
    report={'tiny':tiny(),'panels':{}}
    print(report,flush=True)
    for kind in ('OP','OC','UP','UC'):
        result=[]
        for i,t in enumerate(eyes()):
            steps=[]
            for weak in ([True,False] if kind[1]=='C' else [False]):
                a=logic(t,kind,weak)
                b=relation(t,kind,weak)
                steps.append([weak,a,b])
                assert a==b or 'unknown' in (a,b)
                if a==b=='unsat':
                    break
            print(kind,i,steps,round(monotonic()-start,2),flush=True)
            result.append(steps)
        report['panels'][kind]=result
        (OUT/'structure.json').write_text(json.dumps(report)+'\n')
    report['controls']=controls()
    report['seconds']=monotonic()-start
    (OUT/'structure.json').write_text(json.dumps(report)+'\n')
