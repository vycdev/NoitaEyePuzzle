from cb1252_common import *

def run():
    clock('stage4_handoff_before');x=read(R/'EYE_RESULTS.json');cc=read(R/'COMMON_OBSTRUCTIONS.json');ct=eye();ws,_=geometry()
    assert all(r['tests']['b']['status']==r['tests']['c']['status']=='INFEASIBLE'for r in x['rows'])
    pair=[ws[0],ws[1]];ff=[]
    for w in pair:
        f={}
        for k in range(w['n']):
            a,b=ct[w['i']][w['s']+k],ct[w['j']][w['t']+k]
            assert f.get(a,b)==b;f[a]=b
        assert len(f)==len(set(f.values()));ff.append(f)
    f,g=ff;assert f[33]==15 and g[15]==77 and g[33]==19 and f[19]==65
    assert f[g[33]]==65!=77==g[f[33]]
    cuts=sorted({tuple(c['flags'])for q in cc.values()for c in q['minimum_cores']})
    dump('HANDOFF',dict(all49_primary_extensions_infeasible=True,feasible_H_count_per_tested_set=0,smallest_feasible_H_cycle_type=None,
        obstruction=dict(flags=[0,1],windows=pair,F=[[33,15],[19,65]],G=[[33,19],[15,77]],
            square='F(G(33))=65 !=77=G(F(33))',raw_window_check_without_opening_or_mask_assumptions=True,
            coordinates=[dict(map='F',arrow=[33,15],left=[0,57],right=[2,69]),dict(map='G',arrow=[15,77],left=[1,85],right=[2,60]),dict(map='G',arrow=[33,19],left=[1,65],right=[2,40]),dict(map='F',arrow=[19,65],left=[0,73],right=[2,85])],
            scope='Two literal source copies plus common-reset abelian right actions. No naming/key fit, trimming, nonopening mask or chart composition needed. Copy1 last offset24 supplies one critical arrow.'),
        solver_cuts=[dict(if_model_moves_commute=True,not_all=list(c))for c in cuts],
        solver_instruction='Lanes1-2: add each pair cut only under an abelian/cyclic move-group selector; keep1251 generic TC/K0 clauses separately. In particular moves_commute => not(copy0 and copy1). Do not impose the pair cut on unrestricted TC/K0. To retain the commuting family, relax literal copies jointly and rebuild every implied run/arrow; no independent arrow deletion.',
        universal='The identical0/1 square holds in every48 S3 and736 U maximal survivor. Maximality does not prove source equality: smaller/empty true-copy subsets remain possible, so there is no unconditional exclusion of abelian/cyclic Eye ciphers.',
        information_count='Not applicable to these exact backbones: all full commuting/cyclic extension sets are empty. No decoder run is authorized or proposed under a contradictory source contract.',
        recovery_gate='Unchanged; no Eye key fit/decoder/readability or gate credit.',
        next_agent_only='Enumerate maximal commuting-compatible copy subsets and validate joint edit explanations on fresh prose.'))
    clock('stage4_handoff_complete',guarded_pair_cuts=len(cuts))
if __name__=='__main__':run()
