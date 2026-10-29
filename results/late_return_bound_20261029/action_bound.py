"""Finite-source exact action-design subproblem, single-worker Z3.

This computes conditional key feasibility, not the S0 population optimum.
Site/label gauge removes the initial deck and fixes readers0..A-1. Restrict
actions to a closed L-site orbit containing all readers, within N83. The
complete source paths are constants. No saved key or ciphertext enters.
"""
from common import *
import argparse
from fractions import Fraction as F
from itertools import combinations
import z3
from validate import physical,recount

def build(q,L,late_num=17,late_den=33):
    pt=q['pt'];A=max(x for s in pt for x in s)+1
    # Alphabet length is public source metadata; some rare letters may be absent.
    A=len(q['key']['read'])
    assert A<L<=83
    solver=z3.Solver();solver.set(threads=1,random_seed=256000001)
    U=[z3.Function(f'U{a}',z3.IntSort(),z3.IntSort()) for a in range(A)]
    for a in range(A):
        row=[U[a](i) for i in range(L)]
        solver.add(z3.Distinct(row))
        for x in row:solver.add(x>=0,x<L)
        for b in range(A):solver.add(U[a](b)!=a)
    cache={};outputs=[];terms=0
    # Evaluate W_t(r_a) by applying the prefix backwards to the current reader.
    # Cache exact word+site suffix terms, not just their marginal distribution.
    for word in pt:
        out=[]
        for t,a in enumerate(word):
            expr=z3.IntVal(a);suffix=()
            for b in reversed(word[:t]):
                suffix=(b,)+suffix
                key=suffix,a
                if key not in cache:
                    x=z3.Int(f'x{terms}');terms+=1
                    solver.add(x==U[b](expr),x>=0,x<L)
                    cache[key]=x
                expr=cache[key]
            out.append(expr)
        outputs.append(out)
    hits=[];late=[];opportunities=0
    for i,j in combinations(range(len(pt)),2):
        d=next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),min(len(pt[i]),len(pt[j])))
        if not 0<d<min(len(pt[i]),len(pt[j])):continue
        for ell in range(1,33):
            t=d+ell
            if t>=min(len(pt[i]),len(pt[j])):continue
            y=z3.If(outputs[i][t]==outputs[j][t],1,0)
            hits.append(y);opportunities+=1
            if ell>=17:late.append(y)
    S2=z3.Sum(hits);late_count=z3.Sum(late)
    solver.add(S2>=40,late_den*late_count>=late_num*S2)
    # A sufficient scalar certificate: each message-label count <= 10.
    # The formula below proves the concentration floors independently.
    K=10
    for i,row in enumerate(outputs):
        row=row[OPEN[i]:]
        for c in range(L):solver.add(z3.Sum([z3.If(v==c,1,0) for v in row])<=K)
    ns=[n-o for n,o in zip(LENGTHS,OPEN)];M=sum(ns)
    b_lower=F(83*M,L)-M
    c6_lower=F(83*M,L)-83*K-M+F(sum(n*n for n in ns),M)
    assert b_lower>=F('110.904') and c6_lower>=F('32.509')
    return solver,U,outputs,dict(terms=terms,L=L,A=A,opportunities=opportunities,
        b_lower_fraction=[b_lower.numerator,b_lower.denominator],
        C6_lower_fraction=[c6_lower.numerator,c6_lower.denominator],
        scalar_certificate='Cauchy pooled collision >= M^2/L; individual squared counts <= K*n_i, K=10',
        late_threshold=[late_num,late_den])

def run(index,L,seconds,late_num,late_den):
    clock('action-bound before construction')
    q=json.loads((GEN/'inputs.jsonl').read_text().splitlines()[index])
    solver,U,outputs,meta=build(q,L,late_num,late_den)
    solver.set(timeout=1000*seconds)
    name=f'ACTION_BOUND_{index}_{L}_{late_num}_{late_den}'
    dump(name+'_MODEL.json',dict(**meta,index=index,trial=q['trial'],seconds=seconds,
        input=pin(GEN/'inputs.jsonl'),scientific_scope='one supplied synthetic source path; no population optimum or ESCAPE claim'))
    (GEN/(name+'.smt2')).write_text(solver.sexpr())
    clock(name+' before solve');start=time.monotonic();res=solver.check()
    result=dict(status=str(res),elapsed_seconds=time.monotonic()-start,**meta,
        reason=solver.reason_unknown() if res==z3.unknown else None,statistics=str(solver.statistics()))
    if res==z3.sat:
        m=solver.model();A=meta['A'];Ua=[]
        for a in range(A):
            v=[m.eval(U[a](i)).as_long() for i in range(L)]
            assert sorted(v)==list(range(L));Ua.append(v+list(range(L,83)))
        key=dict(deck=list(range(83)),read=list(range(A)),actions=Ua)
        S=physical(key,q['pt']);v=recount(S)
        assert v['S2']>=40 and late_den*v['bins'][3]>=late_num*v['S2']
        assert F(*v['b_fraction'])>=F('110.904') and F(*v['C6_fraction'])>=F('32.509')
        result.update(scalars=v,physical_roundtrip=True,
            limitation='source-specific key design on one path, not a certified independent-key S0 law')
        dump('generated/'+name+'_key.json',key)
    dump(name+'.json',result);clock(name+' checkpoint '+str(res))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,default=0)
    p.add_argument('--L',type=int,default=31);p.add_argument('--seconds',type=int,default=600)
    p.add_argument('--late-num',type=int,default=17);p.add_argument('--late-den',type=int,default=33)
    a=p.parse_args();run(a.index,a.L,a.seconds,a.late_num,a.late_den)
