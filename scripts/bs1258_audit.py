"""Check inherited puzzle semantics and retractable whole-swap assumptions."""
from bs1258_controls import *
from bs1258_cdcl import SwapCEGAR


def main():
    clock('stage1_inheritance_assumption_audit');same=[]
    for old,new,names in [('scripts/sc1255_model.py','scripts/bs1258_model.py',
        ['inv','readers','moves','keygen','encode','physical','decode','schema','plant','verify','equations','probes','matched_null']),
        ('scripts/sc1255_solver.py','scripts/bs1258_cdcl.py',['legal_support','support_rows','simulate']),
        ('scripts/sc1255_baseline.py','scripts/bs1258_replay.py',['endpoint_equations','replay']),
        ('scripts/rx1254_soft.py','scripts/bs1258_inherited_soft.py',['sinkhorn','evidence','em_step','initialise','relax','row_choices'])]:
        a=ast.parse((ROOT/old).read_text());b=ast.parse((ROOT/new).read_text())
        for name in names:
            aa=next(x for x in a.body if isinstance(x,ast.FunctionDef) and x.name==name)
            bb=next(x for x in b.body if isinstance(x,ast.FunctionDef) and x.name==name)
            assert ast.dump(aa,include_attributes=False)==ast.dump(bb,include_attributes=False),(old,new,name)
            same.append(dict(source=old,copy=new,function=name,identical_AST=True))
    trials=[]
    for i in range(8):
        n=6;a=2;seed=1258000250000+i;rng=random.Random(seed);k=keygen(seed,2,n,a)
        pt=[[rng.randrange(a) for _ in range(8+i)] for _ in range(3)]
        p=dict(n=n,a=a,s=2,q=k['q'],crib=pt,ciphertext=encode(pt,k,n,a),copies=[])
        fixed=[None]*a;h,s,valid,tested=census(p,k['B'],fixed)
        preferred=[(j,()) for j in range(a)]
        eng=SwapCEGAR(p,k['B'],fixed)
        try:r=eng.run(20,preferred=preferred)
        finally:eng.close()
        assert r.get('key') and r['key'] in valid
        assert replay(p,r['key'])
        trials.append(dict(seed=seed,tested=tested,legal_solutions=len(valid),
            released=r['released_assumptions'],seconds=r['seconds'],exact_set_member=True))
    dump('AUDIT1258',dict(utc=utc(),all_pass=True,identical_functions=same,retraction_trials=trials,
        source_function='Only source manifest name changes. Generator/legality/independent certifier functions are unchanged.',
        retraction='Whole support choices are passed as SAT assumptions only; learned exact path clauses stay valid when assumptions are released. Lowest-ranked whole assumption released on UNSAT.'))
    print('AUDIT_PASS',len(same),len(trials),flush=True)


if __name__=='__main__':main()
