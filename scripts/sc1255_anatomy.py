"""Replay deterministic first proposals; never infer lost terminal counters."""
from sc1255_solver import *


def main():
    clock('first_proposal_anatomy')
    rows=[]
    for job in read(R/'INPUTS1255.json')['jobs']:
        tag=job['tag']+f'_k{job["k"]}_SWAPCEGAR'
        op=G/'outputs'/(tag+'.json')
        if not op.exists():continue
        p=read(ROOT/job['input']['path']);result=read(op)
        engine=SwapCEGAR(p['packet'],p['B'],p['fixed'])
        try:
            # This is only the unconstrained initial support proposal, before
            # any endpoint clause. It is not another fitted puzzle search.
            engine.solver.conf_budget(10000)
            assert engine.solver.solve_limited(expect_interrupt=False) is True
            positives={x for x in engine.solver.get_model() if x>0}
            supports=[legal_support(r) if r is not None else
                      tuple(x for x in range(engine.n) if 1+a*engine.n+x in positives)
                      for a,r in enumerate(engine.fixed)]
            out,clauses,locations=simulate(p['packet'],p['B'],support_rows(supports,engine.n),engine.unknown)
            unique=set(map(tuple,clauses));lengths=collections.Counter(map(len,unique))
            observed=result.get('round_history',[])
            if observed:
                assert observed[0]['supports']==[list(supports[a]) for a in engine.unknown]
                assert observed[0]['misses']==len(clauses)
            if result.get('rounds')==1:
                assert result['nogoods']==len(unique)
                assert abs(result['mean_nogood_length']-sum(map(len,unique))/max(1,len(unique)))<1e-12
            rows.append(dict(tag=tag,k=job['k'],language=job['language'],
                status=result['status'],terminal_counters_available='rounds' in result,
                terminal_rounds=result.get('rounds'),terminal_nogoods=result.get('nogoods'),
                terminal_mean_nogood_length=result.get('mean_nogood_length'),
                first_proposal=dict(all_unknown_identity=all(not supports[a] for a in engine.unknown),
                    matches=sum(map(len,out))-len(clauses),mismatches=len(clauses),
                    distinct_nogoods=len(unique),mean_nogood_length=sum(map(len,unique))/max(1,len(unique)),
                    length_histogram=dict(lengths),used_unknown_letters=[a for a in engine.unknown if any(a in r for r in p['packet']['crib'])]),
                observed_first_round_agrees=bool(observed)))
        finally:engine.close()
    dump('ANATOMY1255',dict(utc=utc(),rows=rows,
        scope='Deterministic base-SAT initial proposals only, with exact simulator replay. No endpoint-constrained SAT call, answer read, solver tuning, successful-output selection or regrading.',
        limitation='A foreground-killed worker may lose its terminal counters before its first 100-round progress snapshot. Those counters remain null; replayed first proposals are separate and never substituted for actual totals.'))
    clock('first_proposal_anatomy_complete')


if __name__=='__main__':main()
