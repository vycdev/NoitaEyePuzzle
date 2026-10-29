"""Exact finite-bit-vector action-design oracle on supplied source paths."""
from common import *
import argparse
import z3
from fractions import Fraction as F
from itertools import combinations
from validate import physical,recount

def main(indices,L,num,den,seconds):
    clock('Stage2 BV action oracle before construction')
    inputs=[json.loads(s) for s in (GEN/'inputs.jsonl').read_text().splitlines()]
    qs=[inputs[i] for i in indices];A=len(qs[0]['key']['read'])
    assert all(len(q['key']['read'])==A for q in qs) and A<L<=83
    width=(L-1).bit_length();sort=z3.BitVecSort(width);val=lambda x:z3.BitVecVal(x,width)
    solver=z3.SolverFor('QF_UFBV');solver.set(threads=1,timeout=seconds*1000,random_seed=256000005)
    U=[z3.Function(f'U{a}',sort,sort) for a in range(A)]
    for a in range(A):
        cells=[U[a](val(i)) for i in range(L)];solver.add(z3.Distinct(cells))
        solver.add(*[z3.ULT(x,val(L)) for x in cells])
        solver.add(*[U[a](val(b))!=val(a) for b in range(A)])
    cache={};allhits=[];weighted=[];outputs=[]
    for q in qs:
        X=[]
        for word in q['pt']:
            row=[]
            for t,a in enumerate(word):
                expr=val(a);suffix=()
                for b in reversed(word[:t]):
                    suffix=(b,)+suffix;key=suffix,a
                    if key not in cache:
                        x=z3.BitVec(f'x{len(cache)}',width)
                        solver.add(x==U[b](expr),z3.ULT(x,val(L)));cache[key]=x
                    expr=cache[key]
                row.append(expr)
            X.append(row)
        outputs.append(X)
        for i,j in combinations(range(9),2):
            d=next(t for t,(a,b) in enumerate(zip(q['pt'][i],q['pt'][j])) if a!=b)
            for ell in range(1,33):
                t=d+ell;hit=X[i][t]==X[j][t];allhits.append(hit)
                weighted.append((hit,den-num if ell>=17 else -num))
        # These imply pathwise b/C6 floors in N83, independently of model fit.
        for i,row in enumerate(X):
            for c in range(L):solver.add(z3.PbLe([(x==val(c),1) for x in row[OPEN[i]:]],10))
    solver.add(z3.PbGe([(x,1) for x in allhits],40*len(qs)))
    solver.add(z3.PbGe(weighted,0))
    ns=[l-o for l,o in zip(LENGTHS,OPEN)];M=sum(ns)
    b_floor=F(83*M,L)-M;c_floor=b_floor-830+F(sum(n*n for n in ns),M)
    assert b_floor>=F('110.904') and c_floor>=F('32.509')
    name='BV_ACTION_'+'_'.join(map(str,indices))+f'_{L}_{num}_{den}'
    dump(name+'_MODEL.json',dict(indices=indices,L=L,A=A,terms=len(cache),seconds=seconds,
        threshold=[num,den],b_lower=str(b_floor),C6_lower=str(c_floor),
        source='supplied finite S0 paths; no population integration',
        input=pin(GEN/'inputs.jsonl'),code=pin(OUT/'action_bv.py')))
    (GEN/(name+'.smt2')).write_text(solver.sexpr())
    clock(name+' before solve');start=time.monotonic();res=solver.check()
    out=dict(status=str(res),seconds=time.monotonic()-start,
             reason=solver.reason_unknown() if res==z3.unknown else None,
             statistics=str(solver.statistics()),indices=indices,threshold=[num,den],
             limitation='finite supplied-source design, closed L-site subclass, max10 message/label frequency; neither full-class nor S0-law optimum')
    if res==z3.sat:
        m=solver.model();actions=[]
        for a in range(A):
            u=[m.eval(U[a](val(i))).as_long() for i in range(L)]
            assert sorted(u)==list(range(L));actions.append(u+list(range(L,83)))
        key=dict(deck=list(range(83)),read=list(range(A)),actions=actions)
        vv=[]
        for q in qs:
            S=physical(key,q['pt']);v=recount(S)
            assert F(*v['b_fraction'])>=F('110.904') and F(*v['C6_fraction'])>=F('32.509')
            vv.append(v)
        assert sum(v['S2'] for v in vv)>=40*len(qs)
        assert den*sum(v['bins'][3] for v in vv)>=num*sum(v['S2'] for v in vv)
        out.update(physical_exact=True,packets=vv)
        dump('generated/'+name+'_key.json',key)
    dump(name+'.json',out);clock(name+' checkpoint '+str(res))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--indices',default='0')
    p.add_argument('--L',type=int,default=31);p.add_argument('--num',type=int,default=17)
    p.add_argument('--den',type=int,default=33);p.add_argument('--seconds',type=int,default=900)
    a=p.parse_args();main(list(map(int,a.indices.split(','))),a.L,a.num,a.den,a.seconds)
