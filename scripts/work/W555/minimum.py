"""Exact observation cost on the primary tapes, with a checkable witness lower bound."""
from functools import lru_cache
from time import process_time
from pysat.card import CardEnc
from pysat.solvers import Solver
from trial import G,R,read,write,utc,sc
from decide import test,graph,bounded,backward


def cut(packet,levels):
    c,g=([r[:24+k] for r,k in zip(packet[f],levels,strict=True)] for f in ('crib','glyphs'))
    # Retain token IDs from the full pattern. Missing tokens can be assigned arbitrarily.
    return dict(crib=c,glyphs=g)


def optimum(clauses):
    # Cover any still-unsatisfied clause by increasing one prefix.
    @lru_cache(None)
    def visit(x):
        choices=None
        for c in clauses:
            if all(a<=b for a,b in zip(x,c)):
                options=[i for i,b in enumerate(c) if b<6]
                if choices is None or len(options)<len(choices):
                    choices=options
                    selected=c
        if choices is None:
            return x
        return min((visit(x[:i]+(selected[i]+1,)+x[i+1:]) for i in choices),key=sum)
    return visit((0,)*9)


def check_lower(clauses,cost):
    if not cost:
        return
    with Solver(name='g4') as f:
        for i in range(9):
            for j in range(1,6):
                f.add_clause([6*i+j,-(6*i+j+1)])
        for c in clauses:
            f.add_clause([6*i+k+1 for i,k in enumerate(c) if k<6])
        f.append_formula(CardEnc.atmost(list(range(1,55)),bound=cost-1,top_id=54))
        assert not f.solve()


def lengths(packet,m,w):
    actual=sc.audit.forward_wire(w['deck'],m['move'],w['sites'],packet['crib'])
    levels=[next((j for j,(a,b) in enumerate(zip(r,s)) if a!=b),30)-24
            for r,s in zip(actual,packet['glyphs'])]
    assert min(levels)>=0 and min(levels)<6
    backward(cut(packet,levels),m['move'],w)
    return levels


def run():
    start=process_time()
    tasks={}
    for i,r in read(R/'scores.json')['rows'].items():
        packet,moves=read(G/'filter'/r['pair']/'in.json')
        for m in moves:
            tasks[f"{i}.{m['index']}"]=(packet,m,m['index'] in r['keep'])
    clauses=[]
    proofs=[]
    calls=0
    exact=False
    while len(clauses)<512 and process_time()-start<240:
        levels=optimum(clauses)
        for tag,(p,m,keep) in tasks.items():
            if keep:
                continue
            status,_,w=bounded(graph,cut(p,levels),m)
            calls+=1
            if status=='UNKNOWN':
                break
            if status=='SAT':
                c=lengths(p,m,w)
                assert all(a<=b for a,b in zip(levels,c))
                clauses.append(c)
                proofs.append(dict(tag=tag,trial=levels,matches=c,witness=w))
                break
        else:
            exact=True
            break
        if status=='UNKNOWN':
            break
    levels=optimum(clauses)
    check_lower(clauses,sum(levels))
    best=levels if exact else [6]*9
    final={}
    omitted={}
    for tag,(p,m,keep) in tasks.items():
        out=test(cut(p,best),m)
        assert all(r['verdict']==('SAT' if keep else 'UNSAT') for r in out.values())
        final[tag]=out
        if not keep:
            for i in range(9):
                x=[6]*9
                x[i]=5
                status,_,w=bounded(graph,cut(p,x),m)
                assert status!='UNKNOWN'
                if w:
                    assert lengths(p,m,w)==x
                    omitted.setdefault(i,[]).append(tag)
    write(R/'minimum.json',dict(utc=utc(),cpu=process_time()-start,lower=sum(levels),upper=sum(best),
          best=best,exact=exact,proofs=proofs,final=final,omitted=omitted,calls=calls))
    print('minimum',best,sum(best),len(clauses),calls,omitted)


if __name__=='__main__':
    run()
